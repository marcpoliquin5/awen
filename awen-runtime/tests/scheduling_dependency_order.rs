use awen_runtime::ir::Graph;
use awen_runtime::scheduler::{
    ExecutionPlan, ResourceLimits, ResourceState, Scheduler, SchedulingConstraints, StaticScheduler,
};

fn dependency_graph() -> Graph {
    serde_json::from_str(
        r#"{
            "nodes": [
                {"id":"p","type":"Source","params":{}},
                {"id":"q","type":"Source","params":{}},
                {"id":"a","type":"MZI","params":{}},
                {"id":"b","type":"MZI","params":{}},
                {"id":"j","type":"MZI","params":{}},
                {"id":"k","type":"MZI","params":{}},
                {"id":"z","type":"Detector","params":{}}
            ],
            "edges": [
                {"src_node":"p","dst_node":"a","delay":19},
                {"src_node":"q","dst_node":"b","delay":7},
                {"src_node":"a","dst_node":"j","delay":31},
                {"src_node":"b","dst_node":"j","delay":17},
                {"src_node":"q","dst_node":"k","delay":170},
                {"src_node":"j","dst_node":"z","delay":9},
                {"src_node":"k","dst_node":"z","delay":23}
            ],
            "metadata": {}
        }"#,
    )
    .unwrap()
}

fn constraints() -> SchedulingConstraints {
    SchedulingConstraints {
        coherence_windows: vec![],
        feedback_loops: vec![],
        timing_constraints: vec![],
        resource_limits: ResourceLimits {
            max_wavelengths: 4,
            max_memory_slots: 4,
            max_concurrent_operations: 10,
        },
    }
}

fn assert_timeline(plan: &ExecutionPlan) {
    // Independent earliest-start oracle for 100 ns nodes and the fixture's
    // explicit edge delays, including a late branch at the final join.
    let expected = [
        ("p", 0, 100),
        ("q", 0, 100),
        ("a", 119, 219),
        ("b", 107, 207),
        ("j", 250, 350),
        ("k", 270, 370),
        ("z", 393, 493),
    ];
    assert_eq!(plan.schedule.len(), expected.len());
    for (id, start, end) in expected {
        let node = &plan.schedule[id];
        assert_eq!(
            (node.start_time_ns, node.end_time_ns),
            (start, end),
            "schedule for {id}"
        );
    }
}

#[test]
fn dependency_schedule_is_invariant_under_input_permutation_and_json_replay() {
    let scheduler = StaticScheduler::new();
    let graph = dependency_graph();
    let constraints = constraints();
    let expected = scheduler.schedule(&graph, &constraints, 41071).unwrap();
    assert_timeline(&expected);

    for i in 0..graph.nodes.len() {
        let mut permutation = graph.clone();
        permutation.nodes.rotate_left(i);
        permutation.nodes.reverse();
        permutation.edges.rotate_right(i);
        permutation.edges.reverse();
        let plan = scheduler
            .schedule(&permutation, &constraints, 41071)
            .unwrap();
        assert_timeline(&plan);
        assert_eq!(
            serde_json::to_value(&plan).unwrap(),
            serde_json::to_value(&expected).unwrap()
        );

        let mut replay: ExecutionPlan =
            serde_json::from_slice(&serde_json::to_vec(&plan).unwrap()).unwrap();
        assert_timeline(&replay);
        let state = ResourceState {
            available_wavelengths: vec![],
            available_memory_slots: vec![],
            device_availability: Default::default(),
        };
        scheduler.validate_plan(&replay, &state).unwrap();
        let a = replay.schedule.get_mut("a").unwrap();
        a.end_time_ns = a.start_time_ns;
        assert!(scheduler.validate_plan(&replay, &state).is_err());
    }
}

#[test]
fn rejects_malformed_dependency_graphs() {
    let scheduler = StaticScheduler::new();
    let constraints = constraints();
    let graph = dependency_graph();

    let mut duplicate = graph.clone();
    duplicate.nodes.push(duplicate.nodes[0].clone());

    let mut unknown_source = graph.clone();
    unknown_source.edges[0].src_node = "missing-source".into();

    let mut unknown_destination = graph.clone();
    unknown_destination.edges[0].dst_node = "missing-destination".into();

    let mut cycle = graph.clone();
    let mut edge = graph.edges[0].clone();
    edge.src_node = "z".into();
    edge.dst_node = "p".into();
    cycle.edges.push(edge);

    for (graph, expected) in [
        (duplicate, "Duplicate node"),
        (unknown_source, "Unknown dependency source"),
        (unknown_destination, "Unknown dependency destination"),
        (cycle, "cycle"),
    ] {
        let result = scheduler.schedule(&graph, &constraints, 41071);
        let Err(error) = result else {
            panic!("malformed graph unexpectedly scheduled: {expected}");
        };
        assert!(error.to_string().contains(expected), "{error}");
    }
}
