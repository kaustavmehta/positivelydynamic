// Generic combinational testbench: reads packed input vectors (hex, one per
// line), applies them to the unit under test, writes the outputs (hex).
// Defines: DUT (module name), IW, OW, NV, VEC (input file), OUT (output file)
`timescale 1ns/1ps
module tb;
    reg  [`IW-1:0] mem [0:`NV-1];
    reg  [`IW-1:0] x;
    wire [`OW-1:0] y;
    integer i, fd;
    `DUT dut (.x(x), .y(y));
    initial begin
        $readmemh(`VEC, mem);
        fd = $fopen(`OUT, "w");
        for (i = 0; i < `NV; i = i + 1) begin
            x = mem[i];
            #1;
            $fwrite(fd, "%h\n", y);
        end
        $fclose(fd);
        $finish;
    end
endmodule
