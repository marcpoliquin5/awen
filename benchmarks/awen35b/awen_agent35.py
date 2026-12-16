"""E-055 agents: one host-side Harbor agent over a local OpenAI-compatible server (llama-server), two arms.

The model, server, sampling, task, container and verifier are identical across arms. Only the AWEN layer differs.

    plain   tool_choice="auto"; a reply without a tool call gets one generic nudge to continue; each observation
            keeps its last 8,000 characters; the episode ends when the context is full.
    awen    1. constrained tool calls: tool_choice="required" (llama.cpp enforces the tool-call grammar), so every
               turn is a well-formed bash or finish call; malformed replies are re-asked (up to 3 times)
            2. self-check: the first finish call is answered with a verification checklist; finish is accepted
               on the next finish call
            3. observations keep their first 2,000 and last 6,000 characters (errors at the end, context at the top)
            4. context management: past ~90,000 prompt tokens, earlier turns are replaced by the model's own
               progress notes instead of ending the episode
            5. timeouts are reported to the model with the captured output and a hint to background long jobs

Harbor usage (arm and server via --agent-kwarg):
    -a benchmarks.awen35b.awen_agent35:Awen35Agent -m qwen4-35b-a3b --ak arm=awen --ak server_url=http://127.0.0.1:8080/v1
"""
import asyncio
import json
import time
import urllib.request

from harbor.agents.base import AgentCapabilities, BaseAgent

TOOLS = [
    {'type': 'function', 'function': {
        'name': 'bash',
        'description': 'Run one non-interactive shell command in the task terminal. Returns exit code, stdout, stderr.',
        'parameters': {'type': 'object', 'properties': {
            'command': {'type': 'string'},
            'timeout_sec': {'type': 'integer', 'description': 'default 600, at most 3600'}},
            'required': ['command']}}},
    {'type': 'function', 'function': {
        'name': 'finish',
        'description': 'Declare the task complete, with a one-paragraph summary of what was done.',
        'parameters': {'type': 'object', 'properties': {'summary': {'type': 'string'}}, 'required': ['summary']}}},
]
SYSTEM = ('You are an expert engineer working in a Linux terminal inside a container. Complete the task exactly as '
          'specified. Inspect first, then act, then verify. Use non-interactive commands only (no editors, pagers or '
          'prompts); write files with heredocs or scripts. Put outputs exactly where the task says. When the task is '
          'complete, call finish.')
VERIFY = ('Before finishing, verify your work. Re-read the task and list every requirement (files, paths, names, '
          'formats, outputs, behaviour). Check each one with commands, and run any tests or checker scripts the task '
          'mentions or that exist in the workspace. Fix anything that fails. Call finish again only when every '
          'requirement has been checked.')
NUDGE = 'Continue the task. Use the bash tool to run commands, or call finish when the task is complete.'
COMPACT = ('Write progress notes for yourself so you can continue after earlier messages are removed: what is done, '
           'key findings (paths, commands, errors, values), and exactly what remains. Be concise.')
SAMPLING = {'temperature': 1.0, 'top_p': 0.95, 'top_k': 20, 'min_p': 0.0, 'max_tokens': 8192}
CONTEXT_LIMIT, COMPACT_AT, MAX_STEPS = 131072, 90000, 400


def clip(text, arm):
    text = text or ''
    if arm == 'awen':
        return text if len(text) <= 8000 else text[:2000] + f'\n...[{len(text) - 8000} characters omitted]...\n' + text[-6000:]
    return text if len(text) <= 8000 else f'...[{len(text) - 8000} characters omitted]...\n' + text[-8000:]


class Awen35Agent(BaseAgent):
    capabilities = AgentCapabilities(windows=True, skills=True, mcp_servers=True)
    skip_model_parsing = True

    def __init__(self, *args, arm='awen', server_url='http://127.0.0.1:8080/v1', **kwargs):
        super().__init__(*args, **kwargs)
        if arm not in ('plain', 'awen'):
            raise ValueError('arm must be plain or awen')
        self.arm = arm
        self.url = server_url.rstrip('/')  # passed as an agent kwarg: Harbor rejects --base-url for custom agents

    @staticmethod
    def name():
        return 'awen-35b-terminal'

    def version(self):
        return f'e055-2-{self.arm}'

    async def setup(self, environment):
        pass

    def _complete(self, messages, tool_choice):
        body = {'model': self.model_name or 'local', 'messages': messages, 'tools': TOOLS,
                'tool_choice': tool_choice, **SAMPLING}
        req = urllib.request.Request(self.url + '/chat/completions', data=json.dumps(body).encode(),
                                     headers={'Content-Type': 'application/json', 'Authorization': 'Bearer local'})
        with urllib.request.urlopen(req, timeout=3600) as r:
            return json.loads(r.read())

    async def run(self, instruction, environment, context):
        arm, started = self.arm, time.time()
        messages = [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': instruction}]
        context.cost_usd, context.n_input_tokens, context.n_output_tokens = 0.0, 0, 0
        stats = {'arm': arm, 'steps': 0, 'commands': 0, 'malformed': 0, 'nudges': 0, 'verify_prompts': 0,
                 'compactions': 0, 'timeouts': 0, 'finished': False, 'end': None}
        verified = False
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        with (self.logs_dir / 'awen35-trajectory.jsonl').open('w', encoding='utf-8', buffering=1) as log:
            def record(**kw):
                log.write(json.dumps({'t': round(time.time() - started, 1), **kw}) + '\n')

            for step in range(MAX_STEPS):
                stats['steps'] = step + 1
                try:
                    resp = await asyncio.to_thread(self._complete, messages, 'required' if arm == 'awen' else 'auto')
                except Exception as e:  # server error: retry a few times, then stop
                    record(step=step, server_error=repr(e)[:500])
                    stats['malformed'] += 1
                    if stats['malformed'] > 6:
                        stats['end'] = 'server-errors'
                        break
                    await asyncio.sleep(5)
                    continue
                usage = resp.get('usage') or {}
                context.n_input_tokens += usage.get('prompt_tokens', 0)
                context.n_output_tokens += usage.get('completion_tokens', 0)
                msg = (resp.get('choices') or [{}])[0].get('message') or {}
                calls = msg.get('tool_calls') or []
                record(step=step, usage=usage, content=(msg.get('content') or '')[:2000],
                       reasoning_chars=len(msg.get('reasoning_content') or ''), tool_calls=calls)
                assistant = {'role': 'assistant', 'content': msg.get('content') or ''}
                if msg.get('reasoning_content'):
                    assistant['reasoning_content'] = msg['reasoning_content']
                if not calls:
                    if arm == 'awen':
                        stats['malformed'] += 1
                        if stats['malformed'] > 6:
                            stats['end'] = 'malformed'
                            break
                        continue  # re-ask the same turn; nothing appended
                    stats['nudges'] += 1
                    messages += [assistant, {'role': 'user', 'content': NUDGE}]
                    if stats['nudges'] > 10:
                        stats['end'] = 'no-tool-calls'
                        break
                    continue
                cut_off = set()
                for i, call in enumerate(calls):  # amendment 2: never send unparseable arguments back to the server
                    fn = call.setdefault('function', {})
                    try:
                        json.loads(fn.get('arguments') or '{}')
                    except json.JSONDecodeError:
                        fn['arguments'] = '{}'
                        cut_off.add(i)
                assistant['tool_calls'] = calls
                messages.append(assistant)
                done = False
                for i, call in enumerate(calls):
                    fn = call.get('function') or {}
                    if i in cut_off:
                        stats['malformed'] += 1
                        out = ('Not run: the tool call was cut off at the output limit (8,192 tokens), so its arguments '
                               'were not valid JSON. Write large files in several smaller commands.')
                        record(step=step, observation=out)
                        messages.append({'role': 'tool', 'tool_call_id': call.get('id') or f'call{step}', 'content': out})
                        continue
                    try:
                        args = json.loads(fn.get('arguments') or '{}')
                    except json.JSONDecodeError:
                        args = None
                    if fn.get('name') == 'finish':
                        if arm == 'awen' and not verified:
                            verified = True
                            stats['verify_prompts'] += 1
                            out = VERIFY
                        else:
                            out, done = 'Finished.', True
                    elif fn.get('name') == 'bash' and isinstance(args, dict) and isinstance(args.get('command'), str):
                        timeout = max(1, min(int(args.get('timeout_sec') or 600), 3600))
                        stats['commands'] += 1
                        try:
                            r = await environment.exec(command=args['command'], timeout_sec=timeout)
                            out = json.dumps({'exit_code': r.return_code, 'stdout': clip(r.stdout, arm),
                                              'stderr': clip(r.stderr, arm)})
                        except Exception as e:
                            stats['timeouts'] += 'timed out' in str(e)
                            out = f'Command failed: {str(e)[:500]}'
                            if arm == 'awen' and 'timed out' in str(e):
                                out += ('. Long jobs: run them in the background (nohup ... > log 2>&1 &) and poll '
                                        'the log, or raise timeout_sec.')
                    else:
                        stats['malformed'] += 1
                        out = 'Invalid tool call: use bash with a "command" string, or finish with a "summary".'
                    record(step=step, observation=out[:4000])
                    messages.append({'role': 'tool', 'tool_call_id': call.get('id') or f'call{step}', 'content': out})
                if done:
                    stats['finished'], stats['end'] = True, 'finish'
                    break
                if usage.get('prompt_tokens', 0) > COMPACT_AT:
                    if arm != 'awen':
                        stats['end'] = 'context-full'
                        break
                    notes = await asyncio.to_thread(self._complete, messages + [{'role': 'user', 'content': COMPACT}],
                                                    'none')
                    text = ((notes.get('choices') or [{}])[0].get('message') or {}).get('content') or ''
                    stats['compactions'] += 1
                    record(step=step, compaction=text[:4000])
                    messages = [{'role': 'system', 'content': SYSTEM},
                                {'role': 'user', 'content': instruction + '\n\nYour progress notes so far:\n' + text}]
            else:
                stats['end'] = 'max-steps'
        stats['seconds'] = round(time.time() - started, 1)
        context.metadata = {'scaffold': self.version(), **stats}
