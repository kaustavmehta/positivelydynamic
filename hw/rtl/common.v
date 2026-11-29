// Common helper modules (hand-written for this project).
// All arithmetic here is combinational.

// Signed adder tree: sums N (power of two) signed W-bit values exactly.
// Output width W + log2(N).
module add_tree #(parameter N = 32, parameter W = 16, parameter LOGN = 5) (
    input  [N*W-1:0]          in,
    output [W+LOGN-1:0]       out
);
    generate
        if (N == 1) begin : leaf
            assign out = in[W-1:0];
        end else begin : node
            wire [W+LOGN-2:0] lo, hi;
            add_tree #(.N(N/2), .W(W), .LOGN(LOGN-1)) t_lo (.in(in[(N/2)*W-1:0]),   .out(lo));
            add_tree #(.N(N/2), .W(W), .LOGN(LOGN-1)) t_hi (.in(in[N*W-1:(N/2)*W]), .out(hi));
            assign out = {lo[W+LOGN-2], lo} + {hi[W+LOGN-2], hi};
        end
    endgenerate
endmodule

// Posit encoder with Posit-Standard-2022 rounding:
// round-to-nearest-even on the encoding, saturation to minpos/maxpos
// (never rounds a nonzero value to zero or NaR).
// Inputs: sign, scale (two's complement, SCW bits), FW fraction bits that
// follow the hidden 1, and a sticky bit for anything below them.
// Output: magnitude-and-sign encoded as a two's complement posit.
module posit_encode #(parameter N = 16, parameter ES = 2, parameter FW = 16, parameter SCW = 10) (
    input                  sign,
    input  signed [SCW-1:0] scale,
    input  [FW-1:0]        frac,
    input                  sticky,
    output [N-1:0]         p
);
    localparam integer MAXSC = (N - 2) << ES;
    localparam integer LW = 2 + ES + FW + N;
    localparam integer KW = SCW;   // regime value width (same as scale width, safe)

    wire over  = (scale >  MAXSC);
    wire under = (scale < -MAXSC);

    wire signed [KW-1:0] k = scale >>> ES;
    wire kpos = ~k[KW-1];
    // shift distance: k for k>=0, -k-1 for k<0  (== ~k)
    wire [KW-1:0] r = kpos ? k : ~k;

    wire [LW-1:0] pat;
    generate
        if (ES > 0) begin : g_es
            assign pat = {kpos ? 2'b10 : 2'b01, scale[ES-1:0], frac, {N{1'b0}}};
        end else begin : g_noes
            assign pat = {kpos ? 2'b10 : 2'b01, frac, {N{1'b0}}};
        end
    endgenerate
    wire [LW-1:0] sh  = kpos ? ~((~pat) >> r) : (pat >> r);

    wire [N-2:0] t = sh[LW-1 -: N-1];
    wire G = sh[LW-N];
    wire S = (|sh[LW-N-1:0]) | sticky;
    wire up = G & (t[0] | S);
    wire [N-2:0] tr = t + up;

    wire [N-2:0] mag = over  ? {(N-1){1'b1}} :
                       under ? {{(N-2){1'b0}}, 1'b1} : tr;
    wire [N-1:0] pm = {1'b0, mag};
    assign p = sign ? (~pm + 1'b1) : pm;
endmodule

// Posit decoder built around PACoGen's data_extract_v1 (renamed pa_ copy).
// Requires ES >= 1 (PACoGen limitation).
// sig = {hidden 1, F fraction bits}, F = N-3-ES (maximum fraction length),
// value = (-1)^sign * sig * 2^(scale - F).
module posit_dec_pg #(parameter N = 16, parameter ES = 2, parameter BS = 4, parameter SCW = 8) (
    input  [N-1:0]          in,
    output                  nar,
    output                  zero,
    output                  sign,
    output signed [SCW-1:0] scale,
    output [N-3-ES:0]       sig
);
    localparam F = N - 3 - ES;
    wire nz = |in[N-2:0];
    assign sign = in[N-1];
    assign nar  = in[N-1] & ~nz;
    assign zero = ~in[N-1] & ~nz;
    wire [N-1:0] xin = sign ? -in : in;
    wire rc;
    wire [BS-1:0] regime;
    wire [ES-1:0] ex;
    wire [N-ES-1:0] mant;
    pa_data_extract_v1 #(.N(N), .es(ES)) de (.in(xin), .rc(rc), .regime(regime), .exp(ex), .mant(mant));
    wire signed [SCW-1:0] kk = rc ? $signed({{(SCW-BS){1'b0}}, regime}) : -$signed({{(SCW-BS){1'b0}}, regime});
    assign scale = (kk <<< ES) + $signed({{(SCW-ES){1'b0}}, ex});
    assign sig = {1'b1, mant[N-ES-1 -: F]};
endmodule
