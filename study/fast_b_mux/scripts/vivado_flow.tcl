# Explicit Vivado flow for the fast_b input-MUX timing study.
#
# Mirrors the commands Migen's Vivado toolchain emits for Linien
# (gateware/hw_platform.py sets with_phys_opt = True), split into
#   synth : one synthesis per variant -> synth.dcp
#   impl  : implementation from synth.dcp with a named directive set -> route.dcp,
#           reports, and optionally a bitstream
#
# vivado -mode batch -source vivado_flow.tcl -tclargs synth <gen_build_dir> <verilog_dir> <out_dir>
# vivado -mode batch -source vivado_flow.tcl -tclargs impl  <synth_dcp> <out_dir> <run_name> <write_bit 0|1>

set part xc7z010-clg400-1
set mode [lindex $argv 0]

proc write_reports {out} {
    report_timing_summary -max_paths 20 -report_unconstrained -warn_on_violation \
        -file $out/timing_summary.rpt
    report_timing_summary -no_detailed_paths -file $out/timing_summary_short.rpt
    report_utilization -file $out/utilization.rpt
    report_utilization -hierarchical -file $out/utilization_hierarchical.rpt
    check_timing -verbose -file $out/check_timing.rpt
    report_clock_interaction -file $out/clock_interaction.rpt
    report_route_status -file $out/route_status.rpt
    report_drc -file $out/drc.rpt
    report_methodology -file $out/methodology.rpt
}

if {$mode eq "synth"} {
    lassign [lrange $argv 1 end] gen_dir verilog_dir out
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
    report_timing_summary -file $out/timing_synth.rpt
    report_utilization -file $out/utilization_synth.rpt
    report_utilization -hierarchical -file $out/utilization_hierarchical_synth.rpt
} elseif {$mode eq "impl"} {
    lassign [lrange $argv 1 end] synth_dcp out run write_bit
    file mkdir $out
    # Directive sets. r1_default reproduces the upstream Migen flow exactly.
    switch $run {
        r1_default { set opt {}; set place {}; set route {} }
        r2_explore { set opt {-directive Explore}; set place {-directive Explore}; set route {-directive Explore} }
        r3_extratiming { set opt {}; set place {-directive ExtraTimingOpt}; set route {-directive AggressiveExplore} }
        x_optarea { set opt {-directive ExploreArea}; set place {}; set route {} }
        x_optarea_spread { set opt {-directive ExploreArea}; set place {-directive AltSpreadLogic_high}; set route {} }
        x_optarea_extratiming { set opt {-directive ExploreArea}; set place {-directive ExtraTimingOpt}; set route {-directive AggressiveExplore} }
        x_optarea_netdelay { set opt {-directive ExploreArea}; set place {-directive ExtraNetDelay_high}; set route {} }
        x_optarea_spreadmed { set opt {-directive ExploreArea}; set place {-directive AltSpreadLogic_medium}; set route {} }
        default { error "unknown run $run" }
    }
    open_checkpoint $synth_dcp
    opt_design {*}$opt
    place_design {*}$place
    phys_opt_design -directive AddRetime
    route_design {*}$route
    phys_opt_design
    write_checkpoint -force $out/route.dcp
    write_reports $out
    if {$write_bit} {
        write_bitstream -force $out/top.bit
    }
} else {
    error "mode must be synth or impl"
}
