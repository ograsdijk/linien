### Design timing

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| WNS (ns) | -7.073 | -6.939 | -8.283 | -7.011 | -7.117 | -6.996 |
| TNS (ns) | -21750.98 | -31032.221 | -21291.557 | -17385.918 | -25540.082 | -20025.361 |
| setup failing endpoints | 10762 | 12350 | 8842 | 8969 | 12488 | 10502 |
| WHS (ns) | 0.026 | 0.025 | 0.025 | 0.017 | 0.025 | 0.028 |
| THS (ns) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| hold failing endpoints | 0 | 0 | 0 | 0 | 0 | 0 |

### Utilization

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| LUT | 15537.0 | 15517.0 | 15522.0 | 15661.0 | 15693.0 | 15689.0 |
| FF | 12479.0 | 12446.0 | 12448.0 | 12464.0 | 12491.0 | 12451.0 |
| DSP | 80.0 | 80.0 | 80.0 | 80.0 | 80.0 | 80.0 |
| BRAM | 35.0 | 35.0 | 35.0 | 35.0 | 35.0 | 35.0 |
| Slice | 4392.0 | 4344.0 | 4347.0 | 4397.0 | 4375.0 | 4374.0 |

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
| setup slack (ns) | -1.799 | -2.919 | -2.998 | -1.823 | -0.925 | -1.957 |
| hold slack (ns) | 0.862 | 1.890 | 2.090 | 1.104 | 1.518 | 1.462 |
| setup datapath (ns) | 9.623 | 10.689 | 10.767 | 9.693 | 8.885 | 9.921 |
| setup logic (ns) | 2.430 | 2.766 | 2.608 | 2.727 | 2.062 | 2.497 |
| setup route (ns) | 7.193 | 7.923 | 8.159 | 6.966 | 6.823 | 7.424 |
| logic levels | 6 | 7 | 5 | 6 | 4 | 7 |
| setup endpoint | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] |

### Path group `adcA_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | no_path | no_path | no_path | -2.345 | -2.918 | -3.987 |
| hold slack (ns) | no_path | no_path | no_path | 1.795 | 1.905 | 1.750 |
| setup datapath (ns) |  |  |  | 10.244 | 10.760 | 11.829 |
| setup logic (ns) |  |  |  | 3.116 | 2.440 | 2.822 |
| setup route (ns) |  |  |  | 7.128 | 8.320 | 9.007 |
| logic levels |  |  |  | 7 | 7 | 7 |
| setup endpoint |  |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcB_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | 1.705 | -0.799 | -1.455 | 0.942 | 0.215 | 0.563 |
| hold slack (ns) | 0.411 | 1.527 | 1.259 | 0.659 | 0.693 | 0.734 |
| setup datapath (ns) | 6.248 | 8.558 | 9.215 | 6.986 | 7.738 | 7.391 |
| setup logic (ns) | 2.613 | 2.294 | 2.294 | 2.458 | 2.528 | 2.528 |
| setup route (ns) | 3.635 | 6.264 | 6.921 | 4.528 | 5.210 | 4.863 |
| logic levels | 7 | 5 | 5 | 8 | 6 | 6 |
| setup endpoint | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `select_to_fastB_first`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | no_such_startpoint | no_such_startpoint | no_such_startpoint | -0.700 | -1.280 | -1.343 |
| hold slack (ns) | no_such_startpoint | no_such_startpoint | no_such_startpoint | 0.896 | 1.634 | 1.498 |
| setup datapath (ns) |  |  |  | 8.660 | 9.142 | 9.205 |
| setup logic (ns) |  |  |  | 2.458 | 2.837 | 2.954 |
| setup route (ns) |  |  |  | 6.202 | 6.305 | 6.251 |
| logic levels |  |  |  | 8 | 7 | 7 |
| setup endpoint |  |  |  | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcA_to_pid`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -5.946 | -6.118 | -8.039 | -6.354 | -6.237 | -6.106 |
| hold slack (ns) | 1.961 | 2.186 | 2.186 | 2.269 | 2.171 | 2.083 |
| setup datapath (ns) | 13.957 | 13.953 | 15.817 | 14.259 | 14.192 | 14.110 |
| setup logic (ns) | 9.005 | 8.868 | 8.758 | 8.696 | 8.679 | 8.605 |
| setup route (ns) | 4.952 | 5.085 | 7.059 | 5.563 | 5.513 | 5.505 |
| logic levels | 21 | 21 | 18 | 20 | 20 | 19 |
| setup endpoint | linienmodule_pid_int_reg_reg[32] | linienmodule_pid_int_reg_reg[27] | linienmodule_pid_int_reg_reg[37] | linienmodule_pid_int_reg_reg[40] | linienmodule_pid_int_reg_reg[31] | linienmodule_pid_int_reg_reg[34] |

### Path group `any_to_pid`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -6.531 | -6.457 | -8.283 | -6.551 | -7.088 | -6.744 |
| hold slack (ns) | 0.183 | 0.231 | 0.231 | 0.219 | 0.206 | 0.206 |
| setup datapath (ns) | 14.446 | 14.294 | 16.070 | 14.472 | 14.954 | 14.737 |
| setup logic (ns) | 9.061 | 9.267 | 9.174 | 8.783 | 8.912 | 8.821 |
| setup route (ns) | 5.385 | 5.027 | 6.896 | 5.689 | 6.042 | 5.916 |
| logic levels | 21 | 24 | 23 | 22 | 22 | 22 |
| setup endpoint | linienmodule_pid_int_reg_reg[32] | linienmodule_pid_int_reg_reg[27] | linienmodule_pid_int_reg_reg[37] | linienmodule_pid_int_reg_reg[2] | linienmodule_pid_int_reg_reg[31] | linienmodule_pid_int_reg_reg[34] |

### Path group `any_to_limit_error_signal`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -7.000 | -6.790 | -7.801 | -6.949 | -7.117 | -6.996 |
| hold slack (ns) | 0.026 | 0.172 | 0.170 | 0.144 | 0.102 | 0.166 |
| setup datapath (ns) | 14.735 | 14.618 | 15.659 | 14.660 | 14.829 | 14.718 |
| setup logic (ns) | 6.419 | 5.908 | 6.413 | 6.296 | 5.948 | 5.891 |
| setup route (ns) | 8.316 | 8.710 | 9.246 | 8.364 | 8.881 | 8.827 |
| logic levels | 18 | 17 | 19 | 16 | 17 | 20 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg[4] | linienmodule_limit_error_signal_limitcsr_y_reg[2] | linienmodule_limit_error_signal_limitcsr_y_reg[1] | linienmodule_limit_error_signal_limitcsr_y_reg[6] | linienmodule_limit_error_signal_limitcsr_y_reg[3] | linienmodule_limit_error_signal_limitcsr_y_reg[20] |

### Path group `fastA_to_any`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -7.004 | -6.761 | -7.801 | -6.692 | -6.833 | -6.863 |
| hold slack (ns) | 0.037 | 0.034 | 0.032 | 0.038 | 0.044 | 0.028 |
| setup datapath (ns) | 14.742 | 14.601 | 15.659 | 14.336 | 14.646 | 14.586 |
| setup logic (ns) | 6.478 | 6.045 | 6.413 | 6.100 | 6.097 | 6.006 |
| setup route (ns) | 8.264 | 8.556 | 9.246 | 8.236 | 8.549 | 8.580 |
| logic levels | 18 | 17 | 19 | 16 | 20 | 19 |
| setup endpoint | linienmodule_raw_acquisition_iir_z50_i_11_psdsp_2 | linienmodule_limit_error_signal_limitcsr_y_reg[2] | linienmodule_limit_error_signal_limitcsr_y_reg[1] | linienmodule_raw_acquisition_iir_z50_i_15_psdsp_2 | linienmodule_raw_acquisition_iir_z50_i_4_psdsp_3 | linienmodule_limit_error_signal_limitcsr_y_reg[20] |

### Path group `fastB_to_any`

| metric | original/x_optarea | original/x_optarea_spread | original/x_optarea_extratiming | modified/x_optarea | modified/x_optarea_spread | modified/x_optarea_extratiming |
|---|---|---|---|---|---|---|
| setup slack (ns) | -6.553 | -6.717 | -7.461 | -7.011 | -7.074 | -6.926 |
| hold slack (ns) | 0.032 | 0.025 | 0.025 | 0.017 | 0.045 | 0.052 |
| setup datapath (ns) | 14.357 | 14.541 | 15.319 | 14.734 | 14.706 | 14.647 |
| setup logic (ns) | 6.282 | 6.240 | 6.267 | 6.364 | 6.139 | 5.966 |
| setup route (ns) | 8.075 | 8.301 | 9.052 | 8.370 | 8.567 | 8.681 |
| logic levels | 17 | 18 | 17 | 16 | 16 | 20 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg[4] | linienmodule_limit_error_signal_limitcsr_y_reg[2] | linienmodule_limit_error_signal_limitcsr_y_reg[1] | linienmodule_raw_acquisition_iir_z50_i_14_psdsp_1 | linienmodule_limit_error_signal_limitcsr_y_reg[3] | linienmodule_limit_error_signal_limitcsr_y_reg[20] |
