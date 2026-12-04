# vivado -mode batch -source write_bit.tcl -tclargs <route.dcp> <out.bit>
lassign $argv dcp bit
open_checkpoint $dcp
write_bitstream -force $bit
