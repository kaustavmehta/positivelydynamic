// Exact-accumulation (Kulisch / quire) units, hand-written for this project.

// ---------------------------------------------------------------------------
// Posit quire MAC:  qo = q + a*b  (exact), posit<N,ES>, quire of QW = 16*N bits.
// Quire format (Posit Standard 2022): QW-bit two's complement fixed point,
// lsb weight minpos^2 = 2^(16-8N) (for ES=2); NaR is the pattern 100...0.
// NaR is sticky: NaR input operand or NaR quire gives NaR quire.
// ---------------------------------------------------------------------------
module quire_mac_posit #(parameter N = 16, parameter ES = 2, parameter BS = 4, parameter SCW = 8, parameter SHW = 8) (
    input  [16*N-1:0] q,
    input  [N-1:0]    a,
    input  [N-1:0]    b,
    output [16*N-1:0] qo
);
    localparam QW = 16 * N;
    localparam F = N - 3 - ES;
    localparam integer MAXSC = (N - 2) << ES;   // scale of maxpos
    wire na, za, sa, nb, zb, sb;
    wire signed [SCW-1:0] ea, eb;
    wire [F:0] ma, mb;
    posit_dec_pg #(.N(N), .ES(ES), .BS(BS), .SCW(SCW)) da (.in(a), .nar(na), .zero(za), .sign(sa), .scale(ea), .sig(ma));
    posit_dec_pg #(.N(N), .ES(ES), .BS(BS), .SCW(SCW)) db (.in(b), .nar(nb), .zero(zb), .sign(sb), .scale(eb), .sig(mb));

    wire [2*F+1:0] P = ma * mb;                       // exact significand product
    // bit position (in quire) of P's lsb, plus 2F:  ea+eb+2*MAXSC  (>= 0)
    wire signed [SCW:0] esum = ea + eb + 2 * MAXSC;
    wire [SHW-1:0] shamt = esum[SHW-1:0];
    wire [QW+2*F-1:0] ext = {{(QW-2){1'b0}}, P} << shamt;
    wire [QW-1:0] mag = ext[QW+2*F-1:2*F];            // dropped low bits are provably zero
    wire [QW-1:0] prod = (za | zb) ? {QW{1'b0}} : ((sa ^ sb) ? (~mag + 1'b1) : mag);

    wire qnar = q[QW-1] & ~(|q[QW-2:0]);
    wire [QW-1:0] sum = q + prod;
    assign qo = (na | nb | qnar) ? {1'b1, {(QW-1){1'b0}}} : sum;
endmodule

// ---------------------------------------------------------------------------
// Quire -> posit rounding (Standard 2022 rounding: RNE on encoding, saturate).
// ---------------------------------------------------------------------------
module quire_to_posit #(parameter N = 16, parameter ES = 2, parameter LZW = 8, parameter SCW = 10) (
    input  [16*N-1:0] q,
    output [N-1:0]    p
);
    localparam QW = 16 * N;
    localparam integer MAXSC = (N - 2) << ES;
    localparam FW = N;
    wire qnar  = q[QW-1] & ~(|q[QW-2:0]);
    wire qzero = ~(|q);
    wire s = q[QW-1];
    wire [QW-1:0] mag = s ? (~q + 1'b1) : q;
    wire [LZW-1:0] lz;
    pa_LOD_N #(.N(QW)) lod (.in(mag), .out(lz));      // leading-zero count (PACoGen LOD)
    wire [QW-1:0] norm = mag << lz;
    // leading one at position QW-1-lz; its weight is 2^(QW-1-lz-2*MAXSC)
    wire signed [SCW-1:0] scale = $signed(QW - 1 - 2 * MAXSC) - $signed({1'b0, lz});
    wire [FW-1:0] frac = norm[QW-2 -: FW];
    wire st = |norm[QW-2-FW:0];
    wire [N-1:0] pe;
    posit_encode #(.N(N), .ES(ES), .FW(FW), .SCW(SCW)) enc (.sign(s), .scale(scale), .frac(frac), .sticky(st), .p(pe));
    assign p = qnar ? {1'b1, {(N-1){1'b0}}} : (qzero ? {N{1'b0}} : pe);
endmodule

// ---------------------------------------------------------------------------
// IEEE-style float Kulisch accumulator MAC: {flag,acc} <- {flag,acc} + a*b exact.
// Format: WE exponent bits, T trailing significand bits; subnormals supported.
// acc: ACCW-bit two's complement, lsb weight = (min subnormal)^2 = 2^(2*(2-2^(WE-1)-T)).
// ACCW = (product magnitude bits) + 31 carry-guard bits + 1 sign bit.
// flag: sticky "special" bit, set when any operand is Inf or NaN (the
// accumulator then holds an invalid/overflowed value; Inf vs NaN and the sign
// of Inf are not tracked - simplification).
// ---------------------------------------------------------------------------
module kulisch_mac_fp #(parameter WE = 5, parameter T = 10, parameter ACCW = 112, parameter SHW = 6) (
    input  [ACCW:0]    q,       // {flag, acc}
    input  [WE+T:0]    a,
    input  [WE+T:0]    b,
    output [ACCW:0]    qo
);
    wire [WE-1:0] efa = a[T +: WE], efb = b[T +: WE];
    wire spa = &efa, spb = &efb;
    wire [T:0] ma = {|efa, a[T-1:0]}, mb = {|efb, b[T-1:0]};
    wire [WE-1:0] Ea = (|efa) ? efa : {{(WE-1){1'b0}}, 1'b1};
    wire [WE-1:0] Eb = (|efb) ? efb : {{(WE-1){1'b0}}, 1'b1};
    wire [2*T+1:0] P = ma * mb;
    wire [WE:0] shamt = Ea + Eb - 2'd2;
    wire [ACCW-1:0] mag = {{(ACCW-2*T-2){1'b0}}, P} << shamt;
    wire neg = a[WE+T] ^ b[WE+T];
    wire [ACCW-1:0] prod = neg ? (~mag + 1'b1) : mag;
    assign qo = {q[ACCW] | spa | spb, q[ACCW-1:0] + prod};
endmodule
