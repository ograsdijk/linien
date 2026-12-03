# Vivado flow for the 2f gateware image (fast_b input MUX), xc7z010-clg400-1.
#
# Same commands as Migen's Vivado toolchain for Linien (with_phys_opt = True), with
# the Explore directive on opt/place/route. On Vivado 2026.2 the upstream default
# directives do not fit the design (more slices than the xc7z010 has), Explore does.
#
# vivado -mode batch -source vivado_flow.tcl -tclargs <gen_build_dir> <verilog_dir> <out_dir>

set part xc7z010-clg400-1
lassign $argv gen_dir verilog_dir out
file mkdir $out
cd $gen_dir
create_project -in_memory -part $part
set_property XPM_LIBRARIES {XPM_CDC XPM_MEMORY} [current_project]
foreach f [lsort [glob -directory $verilog_dir *.v]] { read_verilog $f }
read_verilog top.v
read_xdc top.xdc
read_xdc -ref processing_system7_v5_4_processing_system7 \
    [file join $verilog_dir system_processing_system7_0_0.xdc]
synth_design -top top -part $part
write_checkpoint -force $out/synth.dcp
report_utilization -file $out/utilization_synth.rpt

opt_design -directive Explore
place_design -directive Explore
phys_opt_design -directive AddRetime
route_design -directive Explore
phys_opt_design
write_checkpoint -force $out/route.dcp
report_timing_summary -max_paths 20 -report_unconstrained -warn_on_violation \
    -file $out/timing_summary.rpt
report_timing_summary -no_detailed_paths -file $out/timing_summary_short.rpt
report_utilization -file $out/utilization.rpt
report_route_status -file $out/route_status.rpt
report_drc -file $out/drc.rpt
write_bitstream -force $out/top.bit
