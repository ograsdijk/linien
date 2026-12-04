# Dump every failing setup endpoint of a routed design, for classifying the
# violations by where they start.
#
# vivado -mode batch -source failing_paths.tcl -tclargs <route.dcp> <out_dir>
#
# Writes
#   worst_per_endpoint.csv : the worst failing path into each failing endpoint
#   live_per_endpoint.csv  : the worst failing path into each endpoint that starts at a
#                            register that is NOT a CSR storage register ("live" data);
#                            empty if every failing path starts at a CSR
# CSR storage registers are the misoc CSRStorage flops, named *storage_full_reg*.

lassign $argv dcp out mode
file mkdir $out
open_checkpoint $dcp

# Optional mode: "single" fixes the operating-mode CSRs to single-channel lock with
# the full error path (dual_channel = 0, pid_only_mode = 0). These registers only
# change when the user changes the mode, so paths through the unused side of their
# multiplexers never carry data in that mode.
#
# Optional mode "fast" (may be combined, e.g. "single+fast"): analyse setup at the fast
# process corner instead of the slow one. Real silicon lies between the two, so a path
# that fails even at the fast corner fails on every board.
if {"fast" in [split $mode +]} {
    config_timing_corners -corner Slow -delay_type none
    config_timing_corners -corner Fast -delay_type min_max
    puts "timing corner: Fast"
}
if {"single" in [split $mode +]} {
    foreach name {dual_channel pid_only_mode} {
        set pins [get_pins -of [get_cells "linienmodule_${name}_storage_full_reg"] \
            -filter {REF_PIN_NAME == Q}]
        if {[llength $pins] != 1} { error "expected one Q pin for $name, got $pins" }
        set_case_analysis 0 $pins
        puts "case analysis: $name = 0 on $pins"
    }
}

proc dump {paths fname} {
    set f [open $fname w]
    puts $f "slack_ns,datapath_ns,logic_ns,route_ns,logic_levels,start_clock,end_clock,startpoint,endpoint"
    foreach p $paths {
        puts $f [join [list \
            [get_property SLACK $p] \
            [get_property DATAPATH_DELAY $p] \
            [get_property DATAPATH_LOGIC_DELAY $p] \
            [get_property DATAPATH_NET_DELAY $p] \
            [get_property LOGIC_LEVELS $p] \
            [get_property STARTPOINT_CLOCK $p] \
            [get_property ENDPOINT_CLOCK $p] \
            [get_property STARTPOINT_PIN $p] \
            [get_property ENDPOINT_PIN $p]] ,]
    }
    close $f
    puts "wrote [llength $paths] paths to $fname"
}

set common [list -delay_type max -max_paths 200000 -nworst 1 -slack_lesser_than 0]

dump [get_timing_paths {*}$common] $out/worst_per_endpoint.csv

set csr [get_cells -quiet -hier -filter {IS_SEQUENTIAL && NAME =~ "*storage_full_reg*"}]
set live [get_cells -quiet -hier -filter {IS_SEQUENTIAL && NAME !~ "*storage_full_reg*"}]
puts "CSR storage flops: [llength $csr], other sequential cells: [llength $live]"
dump [get_timing_paths {*}$common -from [concat $live [all_inputs]]] $out/live_per_endpoint.csv
