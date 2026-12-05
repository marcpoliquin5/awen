//! Optional backing storage for the AWEN prepared-executable host dispatcher.

/// Deterministic lifecycle telemetry for four host GEMM scratch roles.
/// Backing IDs are local to a pool, not pointers, and are only reused when
/// the same Vec allocation is retained without growing.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct HostScratchStats {
    pub allocations: u64,
    pub reuse_hits: u64,
    pub releases: u64,
    pub dropped: u64,
    pub retained_bytes: usize,
    /// Latest batch: LHS, RHS, transposed weights, and exact product.
    pub last_backing_ids: Option<[u64; 4]>,
}

struct Backing {
    id: u64,
    data: Vec<f64>,
}

/// Holds at most one reusable allocation per scratch role. The supplied cap
/// applies only to retained Vec payload capacity, divided across four roles.
/// It does not cap live allocations, compiler internals, or returned tensors.
/// Keep the pool scoped to its caller's work: cached storage is not securely
/// erased, even though cached Vec lengths and newly acquired contents are reset.
pub struct HostScratchPool {
    budget_per_role_bytes: usize,
    cache: [Option<Backing>; 4],
    stats: HostScratchStats,
}

impl std::fmt::Debug for HostScratchPool {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("HostScratchPool")
            .field("budget_per_role_bytes", &self.budget_per_role_bytes)
            .field("stats", &self.stats)
            .finish_non_exhaustive()
    }
}

impl HostScratchPool {
    pub fn new(max_retained_bytes: usize) -> Self {
        Self {
            budget_per_role_bytes: max_retained_bytes / 4,
            cache: std::array::from_fn(|_| None),
            stats: HostScratchStats::default(),
        }
    }

    pub fn stats(&self) -> HostScratchStats {
        self.stats
    }

    pub(super) fn with_batch<T>(
        &mut self,
        lengths: [usize; 4],
        run: impl FnOnce([&mut [f64]; 4]) -> T,
    ) -> T {
        let mut ids = [0_u64; 4];
        let mut scratch = std::array::from_fn(|role| {
            let len = lengths[role];
            if let Some(mut backing) = self.cache[role].take() {
                self.stats.retained_bytes -= backing.data.capacity() * size_of::<f64>();
                if backing.data.capacity() >= len {
                    self.stats.reuse_hits += 1;
                    ids[role] = backing.id;
                    // Clear before resizing so no old values are visible even on shrink.
                    backing.data.clear();
                    backing.data.resize(len, 0.0);
                    return backing.data;
                }
                self.stats.dropped += 1;
            }
            self.stats.allocations += 1;
            ids[role] = self.stats.allocations;
            vec![0.0; len]
        });
        self.stats.last_backing_ids = Some(ids);
        let outcome = run(scratch.each_mut().map(Vec::as_mut_slice));
        for (role, mut data) in scratch.into_iter().enumerate() {
            self.stats.releases += 1;
            let bytes = data.capacity() * size_of::<f64>();
            if bytes <= self.budget_per_role_bytes {
                self.stats.retained_bytes += bytes;
                data.clear();
                self.cache[role] = Some(Backing {
                    id: ids[role],
                    data,
                });
            } else {
                self.stats.dropped += 1;
            }
        }
        outcome
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn same_backings_are_zeroed_and_released_on_error() {
        let mut pool = HostScratchPool::new(256);
        let mut addresses = [std::ptr::null::<f64>(); 4];
        let outcome: Result<(), &str> = pool.with_batch([8; 4], |storage| {
            for (role, buf) in storage.into_iter().enumerate() {
                addresses[role] = buf.as_ptr();
                buf.fill(f64::NAN);
            }
            Err("simulated consumer error")
        });
        assert_eq!(outcome, Err("simulated consumer error"));
        assert_eq!(pool.stats().retained_bytes, 256);
        for i in 0..4 {
            for j in i + 1..4 {
                assert_ne!(addresses[i], addresses[j]);
            }
        }
        for len in [3, 8] {
            pool.with_batch([len; 4], |storage| {
                for (role, buf) in storage.iter().enumerate() {
                    assert_eq!(buf.as_ptr(), addresses[role]);
                    assert_eq!(buf.len(), len);
                    assert!(buf.iter().all(|v| v.to_bits() == 0));
                }
            });
        }
        let stats = pool.stats();
        assert_eq!(stats.last_backing_ids, Some([1, 2, 3, 4]));
        assert_eq!(
            (stats.allocations, stats.reuse_hits, stats.releases),
            (4, 8, 12)
        );
        assert_eq!(stats.dropped, 0);
    }

    #[test]
    fn debug_only_exposes_stats_and_cached_lengths_are_zero() {
        let mut pool = HostScratchPool::new(256);
        pool.with_batch([8; 4], |storage| {
            for buf in storage {
                buf.fill(9_876_543.25);
            }
        });
        let log = format!("{pool:?}");
        assert!(log.contains("retained_bytes: 256"));
        assert!(!log.contains("9876543"));
        assert!(!log.contains("Backing"));
        assert!(pool
            .cache
            .iter()
            .all(|v| v.as_ref().unwrap().data.is_empty()));
    }

    #[test]
    fn growth_changes_backing_identity_for_only_the_growing_role() {
        let mut pool = HostScratchPool::new(256);
        pool.with_batch([2, 2, 2, 2], |_| ());
        pool.with_batch([3, 2, 2, 2], |_| ());
        let stats = pool.stats();
        assert_eq!(stats.last_backing_ids, Some([5, 2, 3, 4]));
        assert_eq!(
            (stats.allocations, stats.reuse_hits, stats.releases),
            (5, 3, 8)
        );
        assert_eq!(stats.dropped, 1);
        assert_eq!(stats.retained_bytes, 9 * size_of::<f64>());
    }
}
