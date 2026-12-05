use awen_compiler::noise::PhotonicNoiseContract;
use awen_runtime::executable::{
    execute_prepared, execute_prepared_with_host_scratch, DispatchInputs, ExecutionInputs,
    HostScratchPool, HostTensor, PreparedDispatch, PreparedExecutable, EXECUTION_INPUTS_VERSION,
};

fn pack(row_major: &[f64], rows: usize, cols: usize, column: bool) -> Vec<f64> {
    if !column {
        return row_major.to_vec();
    }
    row_major
        .chunks_exact(rows * cols)
        .flat_map(|matrix| {
            (0..cols).flat_map(move |c| (0..rows).map(move |r| matrix[r * cols + c]))
        })
        .collect()
}

fn fixture(column: bool) -> (PreparedExecutable, ExecutionInputs) {
    let layout = if column { "column_major" } else { "row_major" };
    let dispatch = |result_shape| PreparedDispatch {
        tile: [8, 8, 2],
        minimum_effective_bits: 8,
        calibration: "required".to_owned(),
        layout: layout.to_owned(),
        result_shape,
    };
    (
        PreparedExecutable {
            backend_id: "awen.reference.v1".to_owned(),
            abi_major: 1,
            abi_minor: 0,
            dispatches: vec![dispatch(vec![2, 2, 3]), dispatch(vec![1, 2])],
            mlir_bytecode_bytes: 4,
        },
        ExecutionInputs {
            version: EXECUTION_INPUTS_VERSION.to_owned(),
            dispatches: vec![
                DispatchInputs {
                    lhs: HostTensor {
                        shape: vec![2, 2, 2],
                        data: pack(&[1., 2., 3., 4., 0., -2., 1., 1.], 2, 2, column),
                    },
                    rhs: HostTensor {
                        shape: vec![2, 2, 3],
                        data: pack(
                            &[1., 2., 3., 4., 5., 6., 1., 0., -1., 2., 3., 4.],
                            2,
                            3,
                            column,
                        ),
                    },
                },
                DispatchInputs {
                    lhs: HostTensor {
                        shape: vec![1, 1],
                        data: vec![0.],
                    },
                    rhs: HostTensor {
                        shape: vec![1, 2],
                        data: vec![333., -21.],
                    },
                },
            ],
        },
    )
}

#[test]
fn opt_in_native_dispatch_reuses_exact_backings_and_matches_wire_and_oracle() {
    let mut total_batches = 0;
    let mut pool = HostScratchPool::new(256);
    let mut first_snapshot = None;
    for contract in [
        PhotonicNoiseContract::ideal(),
        PhotonicNoiseContract::default(),
    ] {
        for column in [false, true] {
            for seed in [73, 280, 73] {
                let (exe, inputs) = fixture(column);
                let original = execute_prepared(&exe, &inputs, &contract, seed).unwrap();
                let pooled =
                    execute_prepared_with_host_scratch(&exe, &inputs, &contract, seed, &mut pool)
                        .unwrap();
                let bytes = serde_json::to_vec(&pooled).unwrap();
                assert_eq!(bytes, serde_json::to_vec(&original).unwrap());
                assert_eq!(
                    pooled.dispatches[0].reference.data,
                    pack(
                        &[9., 12., 15., 19., 26., 33., -4., -6., -8., 3., 3., 3.],
                        2,
                        3,
                        column
                    )
                );
                assert_eq!(pooled.dispatches[1].reference.data, vec![0., 0.]);
                if first_snapshot.is_none() {
                    first_snapshot = Some((pooled, bytes));
                }
                total_batches += 3;
                let stats = pool.stats();
                assert_eq!(stats.allocations, 4);
                assert_eq!(stats.reuse_hits, 4 * (total_batches - 1));
                assert_eq!(stats.releases, 4 * total_batches);
                assert_eq!(stats.last_backing_ids, Some([1, 2, 3, 4]));
                assert_eq!(stats.retained_bytes, 176);
                assert_eq!(stats.dropped, 0);
            }
        }
    }
    let (first, original_bytes) = first_snapshot.unwrap();
    assert_eq!(serde_json::to_vec(&first).unwrap(), original_bytes);
    eprintln!(
        "native host pool: {total_batches} batches {:?}",
        pool.stats()
    );
}

#[test]
fn budget_caps_retention_and_an_invalid_first_dispatch_does_not_acquire_scratch() {
    let (exe, mut inputs) = fixture(false);
    let contract = PhotonicNoiseContract::ideal();
    let original = execute_prepared(&exe, &inputs, &contract, 3).unwrap();
    for cap in [0, 64] {
        let mut pool = HostScratchPool::new(cap);
        for _ in 0..3 {
            let pooled =
                execute_prepared_with_host_scratch(&exe, &inputs, &contract, 3, &mut pool).unwrap();
            assert_eq!(pooled, original);
            let stats = pool.stats();
            assert!(stats.retained_bytes <= cap);
            assert!(stats.dropped > 0);
            if cap == 0 {
                assert_eq!(stats.retained_bytes, 0);
                assert_eq!(stats.reuse_hits, 0);
            }
        }
    }

    let mut pool = HostScratchPool::new(256);
    inputs.dispatches[0].lhs.shape = vec![usize::MAX, 2, 2];
    let err =
        execute_prepared_with_host_scratch(&exe, &inputs, &contract, 3, &mut pool).unwrap_err();
    assert!(format!("{err:#}").contains("shape element count overflow"));
    assert_eq!(pool.stats().allocations, 0);
    assert_eq!(pool.stats().last_backing_ids, None);
}
