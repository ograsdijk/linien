### Design timing

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| WNS (ns) | -7.002 | -7.112 | -6.858 |
| TNS (ns) | -18249.549 | -27508.182 | -18215.99 |
| setup failing endpoints | 9403 | 12326 | 8467 |
| WHS (ns) | 0.028 | 0.023 | 0.019 |
| THS (ns) | 0.0 | 0.0 | 0.0 |
| hold failing endpoints | 0 | 0 | 0 |

### Utilization

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| LUT | 15495.0 | 15537.0 | 15607.0 |
| FF | 12462.0 | 12453.0 | 12459.0 |
| DSP | 80.0 | 80.0 | 80.0 |
| BRAM | 35.0 | 35.0 | 35.0 |
| Slice | 4382.0 | 4396.0 | 4398.0 |

### check_timing

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| constant_clock | 0 | 0 | 0 |
| generated_clocks | 0 | 0 | 0 |
| latch_loops | 0 | 0 | 0 |
| loops | 0 | 0 | 0 |
| multiple_clock | 0 | 0 | 0 |
| no_clock | 192 | 192 | 192 |
| no_input_delay | 44 | 44 | 44 |
| no_output_delay | 46 | 46 | 46 |
| partial_input_delay | 0 | 0 | 0 |
| partial_output_delay | 0 | 0 | 0 |
| pulse_width_clock | 0 | 0 | 0 |
| unconstrained_internal_endpoints | 253 | 253 | 253 |

### Path group `adcA_to_fastA_first`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -3.445 | -1.964 | -0.874 |
| hold slack (ns) | 1.529 | 1.510 | 1.032 |
| setup datapath (ns) | 11.267 | 9.800 | 8.836 |
| setup logic (ns) | 2.435 | 2.780 | 2.563 |
| setup route (ns) | 8.832 | 7.020 | 6.273 |
| logic levels | 5 | 7 | 7 |
| setup endpoint | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] | linienmodule_fast_a_cordic17_reg[16] |

### Path group `adcA_to_fastB_first`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | no_path | no_path | -2.926 |
| hold slack (ns) | no_path | no_path | 1.416 |
| setup datapath (ns) |  |  | 10.759 |
| setup logic (ns) |  |  | 2.548 |
| setup route (ns) |  |  | 8.211 |
| logic levels |  |  | 7 |
| setup endpoint |  |  | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcB_to_fastB_first`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -0.166 | -0.022 | 0.381 |
| hold slack (ns) | 0.506 | 0.977 | 1.000 |
| setup datapath (ns) | 8.080 | 7.901 | 7.475 |
| setup logic (ns) | 2.655 | 2.514 | 2.629 |
| setup route (ns) | 5.425 | 5.387 | 4.846 |
| logic levels | 6 | 7 | 7 |
| setup endpoint | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] | linienmodule_fast_b_cordic17_reg[16] |

### Path group `select_to_fastB_first`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | no_such_startpoint | no_such_startpoint | -1.098 |
| hold slack (ns) | no_such_startpoint | no_such_startpoint | 1.499 |
| setup datapath (ns) |  |  | 8.937 |
| setup logic (ns) |  |  | 2.239 |
| setup route (ns) |  |  | 6.698 |
| logic levels |  |  | 8 |
| setup endpoint |  |  | linienmodule_fast_b_cordic17_reg[16] |

### Path group `adcA_to_pid`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -6.315 | -6.702 | -6.295 |
| hold slack (ns) | 1.725 | 2.264 | 1.962 |
| setup datapath (ns) | 14.306 | 14.693 | 14.239 |
| setup logic (ns) | 8.932 | 8.752 | 8.675 |
| setup route (ns) | 5.374 | 5.941 | 5.564 |
| logic levels | 20 | 21 | 21 |
| setup endpoint | linienmodule_pid_int_reg_reg[2] | linienmodule_pid_int_reg_reg[13] | linienmodule_pid_int_reg_reg[29] |

### Path group `any_to_pid`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -6.491 | -7.112 | -6.711 |
| hold slack (ns) | 0.239 | 0.212 | 0.158 |
| setup datapath (ns) | 14.395 | 15.097 | 14.621 |
| setup logic (ns) | 8.602 | 9.276 | 9.356 |
| setup route (ns) | 5.793 | 5.821 | 5.265 |
| logic levels | 19 | 25 | 25 |
| setup endpoint | linienmodule_pid_int_reg_reg[2] | linienmodule_pid_int_reg_reg[13] | linienmodule_pid_int_reg_reg[29] |

### Path group `any_to_limit_error_signal`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -6.979 | -7.101 | -6.850 |
| hold slack (ns) | 0.162 | 0.179 | 0.161 |
| setup datapath (ns) | 14.794 | 14.965 | 14.573 |
| setup logic (ns) | 6.122 | 5.901 | 6.258 |
| setup route (ns) | 8.672 | 9.064 | 8.315 |
| logic levels | 18 | 17 | 17 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg[5] | linienmodule_limit_error_signal_limitcsr_y_reg[4] | linienmodule_limit_error_signal_limitcsr_y_reg[1] |

### Path group `fastA_to_any`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -6.944 | -7.101 | -6.829 |
| hold slack (ns) | 0.028 | 0.023 | 0.019 |
| setup datapath (ns) | 14.758 | 14.965 | 14.555 |
| setup logic (ns) | 5.909 | 5.901 | 6.320 |
| setup route (ns) | 8.849 | 9.064 | 8.235 |
| logic levels | 16 | 17 | 17 |
| setup endpoint | linienmodule_limit_error_signal_limitcsr_y_reg[5] | linienmodule_limit_error_signal_limitcsr_y_reg[4] | linienmodule_limit_error_signal_limitcsr_y_reg[1] |

### Path group `fastB_to_any`

| metric | original/r2_explore | original/r3_extratiming | modified/r2_explore |
|---|---|---|---|
| setup slack (ns) | -6.977 | -7.050 | -6.776 |
| hold slack (ns) | 0.041 | 0.042 | 0.029 |
| setup datapath (ns) | 14.877 | 14.922 | 14.595 |
| setup logic (ns) | 5.756 | 5.964 | 6.222 |
| setup route (ns) | 9.121 | 8.958 | 8.373 |
| logic levels | 16 | 18 | 18 |
| setup endpoint | linienmodule_raw_acquisition_iir_z40__0_i_2_psdsp | linienmodule_limit_error_signal_limitcsr_y_reg[4] | linienmodule_limit_error_signal_limitcsr_y_reg[1] |
