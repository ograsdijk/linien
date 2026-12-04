# Path-level timing extraction for the fast_b input-MUX study.
#
# vivado -mode batch -source analyze_paths.tcl -tclargs <route.dcp> <out_dir>
#
# Endpoints were identified in the routed netlist (not assumed from RTL names):
#   ADC capture registers : linienmodule_analog_adca_reg[*], linienmodule_analog_adcb_reg[*]
#   fast_a first stage    : sequential cells linienmodule_fast_a_cordic*  (demodulator CORDIC)
#   fast_b first stage    : sequential cells linienmodule_fast_b_cordic*
#   PID (pid_only_mode)   : sequential cells linienmodule_pid_*, plus the DSP48E1 they use
#   MUX select register   : linienmodule_input_select_storage_full_reg (fast_b prefix not kept)
# Writes paths.csv (one row per named path group, setup and hold) and detailed
# report_timing text for each group, plus ADC net fan-out and placement.

lassign $argv dcp out
file mkdir $out
open_checkpoint $dcp

proc seq {pattern} {
    return [get_cells -quiet -hier -filter "IS_SEQUENTIAL && NAME =~ \"$pattern\""]
}
proc qpins {cells} { return [get_pins -quiet -of $cells -filter {REF_PIN_NAME == Q}] }

set adca [get_cells {linienmodule_analog_adca_reg[*]}]
set adcb [get_cells {linienmodule_analog_adcb_reg[*]}]
set fa_first [seq "linienmodule_fast_a_cordic*"]
set fb_first [seq "linienmodule_fast_b_cordic*"]
set pid_regs [get_cells -quiet -hier -filter {(IS_SEQUENTIAL || REF_NAME == DSP48E1) && NAME =~ "linienmodule_pid_*"}]
set lim_err [seq "linienmodule_limit_error_signal*"]
set fa_all [seq "linienmodule_fast_a_*"]
set fb_all [seq "linienmodule_fast_b_*"]
set select_reg [seq "linienmodule_*input_select_storage_full*"]

# name -> {from to}
set groups [list \
    adcA_to_fastA_first [list [qpins $adca] $fa_first] \
    adcA_to_fastB_first [list [qpins $adca] $fb_first] \
    adcB_to_fastB_first [list [qpins $adcb] $fb_first] \
    select_to_fastB_first [list [qpins $select_reg] $fb_first] \
    adcA_to_pid [list [qpins $adca] $pid_regs] \
    any_to_pid {{} {}} \
    any_to_limit_error_signal {{} {}} \
    fastA_to_any {{} {}} \
    fastB_to_any {{} {}} \
]

set csv [open $out/paths.csv w]
puts $csv "group,delay_type,status,slack_ns,datapath_ns,logic_ns,route_ns,logic_levels,startpoint,endpoint"

foreach {name ft} $groups {
    lassign $ft from to
    switch $name {
        any_to_pid { set to $pid_regs; set from {} }
        any_to_limit_error_signal { set to $lim_err; set from {} }
        fastA_to_any { set from [qpins $fa_all]; set to {} }
        fastB_to_any { set from [qpins $fb_all]; set to {} }
    }
    foreach dt {max min} {
        set args [list -delay_type $dt -max_paths 1 -nworst 1]
        if {[llength $from]} { lappend args -from $from } elseif {$name in {adcA_to_fastB_first select_to_fastB_first}} {
            puts $csv "$name,$dt,no_such_startpoint,,,,,,,"; continue
        }
        if {[llength $to]} { lappend args -to $to }
        set p [get_timing_paths {*}$args]
        if {![llength $p]} { puts $csv "$name,$dt,no_path,,,,,,,"; continue }
        set row [list $name $dt ok \
            [get_property SLACK $p] [get_property DATAPATH_DELAY $p] \
            [get_property DATAPATH_LOGIC_DELAY $p] [get_property DATAPATH_NET_DELAY $p] \
            [get_property LOGIC_LEVELS $p] \
            [get_property PARENT_CELL [get_property STARTPOINT_PIN $p]] \
            [get_property PARENT_CELL [get_property ENDPOINT_PIN $p]]]
        puts $csv [join $row ,]
        report_timing -of_objects $p -file $out/path_${name}_${dt}.rpt
    }
}
close $csv

# ADC fan-out and placement of the capture registers
set f [open $out/adc_fanout.txt w]
foreach c [lsort -dictionary [get_property NAME [concat $adca $adcb]]] {
    set cell [get_cells $c]
    set net [get_nets -of [get_pins -of $cell -filter {REF_PIN_NAME == Q}]]
    puts $f "$c loc=[get_property LOC $cell] fanout=[get_property FLAT_PIN_COUNT $net] net=[get_property NAME $net]"
}
close $f

# where the first-stage registers ended up (bounding box), for placement comparison
set f [open $out/placement.txt w]
foreach {label cells} [list adcA $adca adcB $adcb fastA_first $fa_first fastB_first $fb_first pid_ff [seq "linienmodule_pid_*"]] {
    set xs {}; set ys {}
    foreach s [get_property LOC $cells] {
        if {[regexp {X(\d+)Y(\d+)} $s -> x y]} { lappend xs $x; lappend ys $y }
    }
    if {[llength $xs]} {
        puts $f "$label n=[llength $cells] x=[tcl::mathfunc::min {*}$xs]..[tcl::mathfunc::max {*}$xs] y=[tcl::mathfunc::min {*}$ys]..[tcl::mathfunc::max {*}$ys]"
    }
}
close $f
puts "analysis written to $out"
