### Design timing

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| WNS (ns) | -7.626 | -6.827 | -6.663 | -7.797 | -7.652 | -7.727 |
| TNS (ns) | -28296.166 | -26639.711 | -18726.711 | -22821.225 | -25041.967 | -21285.371 |
| setup failing endpoints | 12550 | 11849 | 9701 | 10321 | 10347 | 9133 |
| WHS (ns) | 0.028 | 0.02 | 0.02 | 0.025 | 0.018 | 0.025 |
| THS (ns) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| hold failing endpoints | 0 | 0 | 0 | 0 | 0 | 0 |

### Utilization

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| LUT | 15678.0 | 15704.0 | 15715.0 | 15398.0 | 15412.0 | 15419.0 |
| FF | 12448.0 | 12459.0 | 12437.0 | 12502.0 | 12444.0 | 12439.0 |
| DSP | 80.0 | 80.0 | 80.0 | 80.0 | 80.0 | 80.0 |
| BRAM | 35.0 | 35.0 | 35.0 | 35.0 | 35.0 | 35.0 |
| Slice | 4377.0 | 4396.0 | 4397.0 | 4325.0 | 4356.0 | 4358.0 |

### check_timing

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| constant_clock | 0 | 0 | 0 | 0 | 0 | 0 |
| generated_clocks | 0 | 0 | 0 | 0 | 0 | 0 |
| latch_loops | 0 | 0 | 0 | 0 | 0 | 0 |
| loops | 0 | 0 | 0 | 0 | 0 | 0 |
| multiple_clock | 0 | 0 | 0 | 0 | 0 | 0 |
| no_clock | 192 | 192 | 192 | 192 | 192 | 192 |
| no_input_delay | 44 | 44 | 44 | 44 | 44 | 44 |
| no_output_delay | 46 | 46 | 46 | 46 | 46 | 46 |
| partial_input_delay | 0 | 0 | 0 | 0 | 0 | 0 |
| partial_output_delay | 0 | 0 | 0 | 0 | 0 | 0 |
| pulse_width_clock | 0 | 0 | 0 | 0 | 0 | 0 |
| unconstrained_internal_endpoints | 253 | 253 | 253 | 253 | 253 | 253 |

### Path group `adcA_to_fastA_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -0.204 | -2.246 | -2.162 | -0.127 | -2.211 | -1.095 |
| hold slack (ns) | 1.010 | 1.233 | 1.255 | 0.957 | 1.276 | 1.372 |
| setup datapath (ns) | 8.062 | 10.092 | 10.005 | 8.030 | 10.083 | 8.887 |
| setup logic (ns) | 2.653 | 2.251 | 2.335 | 2.521 | 2.339 | 2.331 |
| setup route (ns) | 5.409 | 7.841 | 7.670 | 5.509 | 7.744 | 6.556 |
| logic levels | 6 | 4 | 6 | 5 | 4 | 5 |
| setup endpoint | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] |

### Path group `adcA_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | no_path | no_path | no_path | -1.002 | -1.358 | -0.880 |
| hold slack (ns) | no_path | no_path | no_path | 0.650 | 1.147 | 1.421 |
| setup datapath (ns) |  |  |  | 8.899 | 9.144 | 8.667 |
| setup logic (ns) |  |  |  | 2.199 | 2.396 | 2.530 |
| setup route (ns) |  |  |  | 6.700 | 6.748 | 6.137 |
| logic levels |  |  |  | 7 | 6 | 6 |
| setup endpoint |  |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcB_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | 1.301 | -1.654 | -2.285 | 0.677 | 1.907 | 1.673 |
| hold slack (ns) | 0.324 | 0.674 | 0.621 | 0.383 | 0.418 | 0.445 |
| setup datapath (ns) | 6.648 | 9.494 | 10.135 | 7.236 | 6.061 | 6.307 |
| setup logic (ns) | 2.609 | 2.499 | 2.636 | 2.199 | 2.662 | 2.399 |
| setup route (ns) | 4.039 | 6.995 | 7.499 | 5.037 | 3.399 | 3.908 |
| logic levels | 5 | 5 | 5 | 7 | 7 | 6 |
| setup endpoint | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `select_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | no_such_startpoint | no_such_startpoint | no_such_startpoint | 0.941 | 1.383 | 1.171 |
| hold slack (ns) | no_such_startpoint | no_such_startpoint | no_such_startpoint | 0.518 | 0.721 | 0.679 |
| setup datapath (ns) |  |  |  | 6.983 | 6.602 | 6.814 |
| setup logic (ns) |  |  |  | 2.469 | 2.230 | 2.589 |
| setup route (ns) |  |  |  | 4.514 | 4.372 | 4.225 |
| logic levels |  |  |  | 8 | 5 | 7 |
| setup endpoint |  |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcA_to_pid`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -6.465 | -6.082 | -5.926 | -6.882 | -6.880 | -7.531 |
| hold slack (ns) | 1.916 | 2.163 | 2.044 | 2.212 | 2.131 | 2.031 |
| setup datapath (ns) | 14.408 | 14.066 | 13.911 | 14.855 | 14.705 | 15.379 |
| setup logic (ns) | 8.964 | 8.656 | 8.773 | 8.913 | 8.713 | 8.778 |
| setup route (ns) | 5.444 | 5.410 | 5.138 | 5.942 | 5.992 | 6.601 |
| logic levels | 20 | 20 | 21 | 21 | 20 | 21 |
| setup endpoint | linienmodule_pid_int_reg_reg[6] | linienmodule_pid_int_reg_reg[6] | linienmodule_pid_int_reg_reg[5] | linienmodule_pid_int_reg_reg[5] | linienmodule_pid_int_reg_reg[32] | linienmodule_pid_int_reg_reg[3] |

### Path group `any_to_pid`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -6.872 | -6.475 | -6.406 | -7.133 | -7.025 | -7.727 |
| hold slack (ns) | 0.239 | 0.231 | 0.231 | 0.239 | 0.239 | 0.216 |
| setup datapath (ns) | 14.829 | 14.463 | 14.390 | 15.115 | 14.937 | 15.654 |
| setup logic (ns) | 9.563 | 8.690 | 8.801 | 9.272 | 9.134 | 9.249 |
| setup route (ns) | 5.266 | 5.773 | 5.589 | 5.843 | 5.803 | 6.405 |
| logic levels | 24 | 21 | 22 | 23 | 23 | 24 |
| setup endpoint | linienmodule_pid_int_reg_reg[6] | linienmodule_pid_int_reg_reg[6] | linienmodule_pid_int_reg_reg[5] | linienmodule_pid_int_reg_reg[5] | linienmodule_pid_int_reg_reg[39] | linienmodule_pid_int_reg_reg[3] |

### Path group `any_to_limit_error_signal`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -7.502 | -6.728 | -6.663 | -7.457 | -7.626 | -7.456 |
| hold slack (ns) | 0.030 | 0.179 | 0.180 | 0.165 | 0.158 | 0.159 |
| setup datapath (ns) | 15.251 | 14.428 | 14.359 | 15.287 | 15.369 | 15.267 |
| setup logic (ns) | 6.467 | 6.118 | 6.053 | 6.608 | 6.296 | 6.428 |
| setup route (ns) | 8.784 | 8.310 | 8.306 | 8.679 | 9.073 | 8.839 |
| logic levels | 19 | 18 | 16 | 19 | 17 | 18 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg | linienmodule_limit_error_signal_limitcsr_y_reg[22] | linienmodule_limit_error_signal_limitcsr_y_reg[22] | linienmodule_limit_error_signal_limitcsr_y__3_i_1_psdsp | linienmodule_limit_error_signal_limitcsr_y__2_i_1_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[8] |

### Path group `fastA_to_any`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -7.393 | -6.740 | -6.527 | -7.332 | -7.384 | -7.288 |
| hold slack (ns) | 0.034 | 0.020 | 0.020 | 0.025 | 0.045 | 0.045 |
| setup datapath (ns) | 15.113 | 14.498 | 14.138 | 15.141 | 15.128 | 15.127 |
| setup logic (ns) | 6.302 | 6.122 | 6.298 | 6.649 | 5.798 | 6.202 |
| setup route (ns) | 8.811 | 8.376 | 7.840 | 8.492 | 9.330 | 8.925 |
| logic levels | 19 | 17 | 17 | 19 | 15 | 17 |
| setup endpoint | linienmodule_raw_acquisition_iir_z50_i_14_psdsp_3 | linienmodule_raw_acquisition_iir_z40__0_i_5_psdsp_2 | linienmodule_limit_error_signal_limitcsr_y_reg[22] | linienmodule_raw_acquisition_iir_z50_i_9_psdsp_1 | linienmodule_limit_error_signal_limitcsr_y__2_i_1_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[8] |

### Path group `fastB_to_any`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -7.414 | -6.749 | -6.616 | -6.955 | -7.618 | -7.456 |
| hold slack (ns) | 0.028 | 0.031 | 0.032 | 0.083 | 0.051 | 0.050 |
| setup datapath (ns) | 15.163 | 14.504 | 14.256 | 14.758 | 15.352 | 15.267 |
| setup logic (ns) | 6.657 | 6.118 | 6.233 | 6.398 | 6.153 | 6.428 |
| setup route (ns) | 8.506 | 8.386 | 8.023 | 8.360 | 9.199 | 8.839 |
| logic levels | 20 | 18 | 17 | 19 | 19 | 18 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg | linienmodule_raw_acquisition_iir_z40__0_i_5_psdsp_2 | linienmodule_raw_acquisition_iir_z30__0_i_1_psdsp_1 | linienmodule_raw_acquisition_iir_z50_i_9_psdsp_1 | linienmodule_limit_error_signal_limitcsr_y__2_i_1_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[8] |
