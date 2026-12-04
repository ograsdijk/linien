### Design timing

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| WNS (ns) | -7.212 | -7.336 | -7.644 | -7.494 | -7.552 |
| TNS (ns) | -24451.123 | -27398.729 | -19372.748 | -24658.998 | -21744.994 |
| setup failing endpoints | 11067 | 12419 | 9052 | 10784 | 8914 |
| WHS (ns) | 0.031 | 0.024 | 0.021 | 0.047 | 0.035 |
| THS (ns) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| hold failing endpoints | 0 | 0 | 0 | 0 | 0 |

### Utilization

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| LUT | 15687.0 | 15685.0 | 15400.0 | 15423.0 | 15432.0 |
| FF | 12430.0 | 12451.0 | 12482.0 | 12469.0 | 12441.0 |
| DSP | 80.0 | 80.0 | 80.0 | 80.0 | 80.0 |
| BRAM | 35.0 | 35.0 | 35.0 | 35.0 | 35.0 |
| Slice | 4372.0 | 4387.0 | 4334.0 | 4371.0 | 4373.0 |

### check_timing

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| constant_clock | 0 | 0 | 0 | 0 | 0 |
| generated_clocks | 0 | 0 | 0 | 0 | 0 |
| latch_loops | 0 | 0 | 0 | 0 | 0 |
| loops | 0 | 0 | 0 | 0 | 0 |
| multiple_clock | 0 | 0 | 0 | 0 | 0 |
| no_clock | 192 | 192 | 192 | 192 | 192 |
| no_input_delay | 44 | 44 | 44 | 44 | 44 |
| no_output_delay | 46 | 46 | 46 | 46 | 46 |
| partial_input_delay | 0 | 0 | 0 | 0 | 0 |
| partial_output_delay | 0 | 0 | 0 | 0 | 0 |
| pulse_width_clock | 0 | 0 | 0 | 0 | 0 |
| unconstrained_internal_endpoints | 253 | 253 | 253 | 253 | 253 |

### Path group `adcA_to_fastA_first`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | 0.817 | -0.651 | -2.436 | -0.918 | -2.068 |
| hold slack (ns) | 0.866 | 1.013 | 1.080 | 1.292 | 1.400 |
| setup datapath (ns) | 7.017 | 8.463 | 10.265 | 8.668 | 9.905 |
| setup logic (ns) | 2.284 | 2.392 | 2.723 | 1.949 | 1.927 |
| setup route (ns) | 4.733 | 6.071 | 7.542 | 6.719 | 7.978 |
| logic levels | 7 | 5 | 7 | 4 | 5 |
| setup endpoint | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] |

### Path group `adcA_to_fastB_first`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | no_path | no_path | -2.575 | -0.632 | -0.783 |
| hold slack (ns) | no_path | no_path | 0.727 | 1.218 | 1.323 |
| setup datapath (ns) |  |  | 10.394 | 8.425 | 8.579 |
| setup logic (ns) |  |  | 2.584 | 2.735 | 2.563 |
| setup route (ns) |  |  | 7.810 | 5.690 | 6.016 |
| logic levels |  |  | 8 | 6 | 7 |
| setup endpoint |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcB_to_fastB_first`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | 0.672 | 2.061 | 0.913 | 0.825 | 1.634 |
| hold slack (ns) | 0.322 | 0.277 | 0.423 | 0.250 | 0.250 |
| setup datapath (ns) | 7.281 | 5.919 | 6.999 | 7.047 | 6.168 |
| setup logic (ns) | 2.364 | 2.349 | 2.659 | 2.636 | 2.671 |
| setup route (ns) | 4.917 | 3.570 | 4.340 | 4.411 | 3.497 |
| logic levels | 5 | 6 | 8 | 7 | 6 |
| setup endpoint | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `select_to_fastB_first`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | no_such_startpoint | no_such_startpoint | 2.116 | 1.240 | 1.585 |
| hold slack (ns) | no_such_startpoint | no_such_startpoint | 0.386 | 0.640 | 0.578 |
| setup datapath (ns) |  |  | 5.853 | 6.648 | 6.304 |
| setup logic (ns) |  |  | 1.553 | 2.712 | 2.712 |
| setup route (ns) |  |  | 4.300 | 3.936 | 3.592 |
| logic levels |  |  | 4 | 7 | 7 |
| setup endpoint |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcA_to_pid`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | -6.606 | -6.698 | -7.025 | -6.890 | -7.376 |
| hold slack (ns) | 2.073 | 2.055 | 2.292 | 2.033 | 2.026 |
| setup datapath (ns) | 14.472 | 14.662 | 14.925 | 14.717 | 15.173 |
| setup logic (ns) | 8.499 | 8.873 | 9.130 | 8.700 | 8.893 |
| setup route (ns) | 5.973 | 5.789 | 5.795 | 6.017 | 6.280 |
| logic levels | 19 | 20 | 22 | 20 | 22 |
| setup endpoint | linienmodule_pid_int_reg_reg[29] | linienmodule_pid_int_reg_reg[25] | linienmodule_pid_int_reg_reg[33] | linienmodule_pid_int_reg_reg[19] | linienmodule_pid_int_reg_reg[8] |

### Path group `any_to_pid`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | -6.693 | -6.908 | -7.322 | -7.273 | -7.552 |
| hold slack (ns) | 0.158 | 0.239 | 0.231 | 0.231 | 0.231 |
| setup datapath (ns) | 14.561 | 14.871 | 15.306 | 15.102 | 15.349 |
| setup logic (ns) | 8.972 | 9.184 | 9.521 | 8.964 | 9.033 |
| setup route (ns) | 5.589 | 5.687 | 5.785 | 6.138 | 6.316 |
| logic levels | 22 | 24 | 24 | 24 | 25 |
| setup endpoint | linienmodule_pid_int_reg_reg[29] | linienmodule_pid_int_reg_reg[25] | linienmodule_pid_int_reg_reg[33] | linienmodule_pid_int_reg_reg[19] | linienmodule_pid_int_reg_reg[8] |

### Path group `any_to_limit_error_signal`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | -6.915 | -7.146 | -7.493 | -7.449 | -7.493 |
| hold slack (ns) | 0.097 | 0.048 | 0.183 | 0.135 | 0.187 |
| setup datapath (ns) | 14.624 | 14.894 | 15.322 | 15.164 | 15.029 |
| setup logic (ns) | 6.077 | 6.168 | 6.496 | 6.565 | 6.293 |
| setup route (ns) | 8.547 | 8.726 | 8.826 | 8.599 | 8.736 |
| logic levels | 20 | 20 | 18 | 18 | 19 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg[12] | linienmodule_limit_error_signal_limitcsr_y_reg | linienmodule_limit_error_signal_limitcsr_y__5_i_1_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[10] | linienmodule_limit_error_signal_limitcsr_y_reg[10] |

### Path group `fastA_to_any`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | -7.080 | -7.227 | -7.395 | -7.194 | -7.490 |
| hold slack (ns) | 0.031 | 0.040 | 0.033 | 0.047 | 0.047 |
| setup datapath (ns) | 14.864 | 14.953 | 15.090 | 14.907 | 15.034 |
| setup logic (ns) | 5.985 | 6.312 | 6.823 | 6.053 | 6.458 |
| setup route (ns) | 8.879 | 8.641 | 8.267 | 8.854 | 8.576 |
| logic levels | 19 | 18 | 18 | 17 | 18 |
| setup endpoint | linienmodule_raw_acquisition_iir_z50_i_7_psdsp | linienmodule_raw_acquisition_iir_z40__0_i_5_psdsp_1 | linienmodule_raw_acquisition_iir_z50_i_8_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[10] | linienmodule_limit_error_signal_limitcsr_y_reg[10] |

### Path group `fastB_to_any`

| metric | original/r1_default | original/x_optarea | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|
| setup slack (ns) | -7.051 | -6.904 | -7.192 | -7.154 | -7.480 |
| hold slack (ns) | 0.078 | 0.028 | 0.049 | 0.054 | 0.052 |
| setup datapath (ns) | 14.730 | 14.653 | 14.882 | 14.975 | 15.002 |
| setup logic (ns) | 5.898 | 5.957 | 6.173 | 6.001 | 6.216 |
| setup route (ns) | 8.832 | 8.696 | 8.709 | 8.974 | 8.786 |
| logic levels | 18 | 20 | 20 | 18 | 18 |
| setup endpoint | linienmodule_raw_acquisition_iir_z50_i_7_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg | linienmodule_raw_acquisition_iir_z50_i_8_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[9] | linienmodule_limit_error_signal_limitcsr_y_reg[10] |
