// MX block dot products and integer / fixed-point units (hand-written).

// ---------------------------------------------------------------------------
// MXINT8 32-element block dot product (OCP MX v1.0).
// x = {sa[7:0], sb[7:0], a[31..0] (8b each), b[31..0] (8b each)}
// Elements are 8-bit two's complement with implicit scale 2^-6.
// Output y = {nan, esum[8:0], sum[20:0]}:
//   result = sum * 2^(esum - 254) * 2^-12      (exact; no rounding)
//   nan = (sa == 0xFF) | (sb == 0xFF)          (E8M0 NaN encoding)
// Simplification: the final normalisation / conversion of (sum, esum) into
// FP32 is not included (it would be shared by the 32 element MACs).
// ---------------------------------------------------------------------------
module mxint8_dot32 (
    input  [527:0] x,
    output [30:0]  y
);
    wire [7:0] sa = x[527:520], sb = x[519:512];
    wire [255:0] A = x[511:256], B = x[255:0];
    wire [32*16-1:0] prods;
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : el
            wire signed [7:0] ai = A[8*i +: 8];
            wire signed [7:0] bi = B[8*i +: 8];
            wire signed [15:0] pi = ai * bi;
            assign prods[16*i +: 16] = pi;
        end
    endgenerate
    wire [20:0] sum;
    add_tree #(.N(32), .W(16), .LOGN(5)) tree (.in(prods), .out(sum));
    wire [8:0] esum = sa + sb;
    wire nan = (&sa) | (&sb);
    assign y = {nan, esum, sum};
endmodule

// ---------------------------------------------------------------------------
// MXFP8 (E4M3) 32-element block dot product (OCP MX v1.0).
// Elements: OCP FP8 E4M3 (bias 7, subnormals, no Inf, NaN = S.1111.111).
// Each product is exact: (4b x 4b significand) aligned into a 36-bit fixed
// point word (lsb weight 2^-18); the 32 products are summed exactly by an
// adder tree into a 42-bit two's complement result.
// Output y = {nan, esum[8:0], sum[41:0]}:
//   result = sum * 2^-18 * 2^(esum - 254)
//   nan = any element NaN | sa == 0xFF | sb == 0xFF
// Simplification: exact (wider than spec-minimum) accumulation; no final
// conversion of (sum, esum) to FP32.
// ---------------------------------------------------------------------------
module mxfp8_dot32 (
    input  [527:0] x,
    output [51:0]  y
);
    wire [7:0] sa = x[527:520], sb = x[519:512];
    wire [255:0] A = x[511:256], B = x[255:0];
    wire [32*37-1:0] prods;
    wire [31:0] nans;
    genvar i;
    generate
        for (i = 0; i < 32; i = i + 1) begin : el
            wire [7:0] ai = A[8*i +: 8];
            wire [7:0] bi = B[8*i +: 8];
            wire [3:0] ea = ai[6:3], eb = bi[6:3];
            wire [3:0] ma = {|ea, ai[2:0]}, mb = {|eb, bi[2:0]};
            wire [3:0] Ea = (|ea) ? ea : 4'd1;
            wire [3:0] Eb = (|eb) ? eb : 4'd1;
            wire [7:0] p = ma * mb;
            wire [4:0] sh = Ea + Eb - 5'd2;          // 0..28
            wire [35:0] mag = {28'd0, p} << sh;
            wire neg = ai[7] ^ bi[7];
            assign prods[37*i +: 37] = neg ? -{1'b0, mag} : {1'b0, mag};
            assign nans[i] = (&ai[6:0]) | (&bi[6:0]);
        end
    endgenerate
    wire [41:0] sum;
    add_tree #(.N(32), .W(37), .LOGN(5)) tree (.in(prods), .out(sum));
    wire [8:0] esum = sa + sb;
    wire nan = (|nans) | (&sa) | (&sb);
    assign y = {nan, esum, sum};
endmodule

// ---------------------------------------------------------------------------
// Integer / fixed-point units
// ---------------------------------------------------------------------------
module int8_mul_core (input [15:0] x, output [15:0] y);
    wire signed [7:0] a = x[15:8], b = x[7:0];
    assign y = a * b;
endmodule

// acc (32b, wraps mod 2^32) + a*b
module int8_mac32_core (input [47:0] x, output [31:0] y);
    wire signed [7:0] a = x[47:40], b = x[39:32];
    wire [31:0] acc = x[31:0];
    wire signed [15:0] p = a * b;
    assign y = acc + {{16{p[15]}}, p};
endmodule

module fix_add32 (input [63:0] x, output [31:0] y);
    assign y = x[63:32] + x[31:0];
endmodule

module fix_add64 (input [127:0] x, output [63:0] y);
    assign y = x[127:64] + x[63:0];
endmodule

// signed 32x32 -> full 64-bit product (Qm.n scaling is wiring only)
module fix_mul32 (input [63:0] x, output [63:0] y);
    wire signed [31:0] a = x[63:32], b = x[31:0];
    wire signed [63:0] p = a * b;
    assign y = p;
endmodule
