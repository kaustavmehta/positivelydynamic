// In-house posit<N,ES> decoder, multiplier and adder (hand-written for this
// project, same style as the quire units).  ES >= 0 is supported (PACoGen
// cannot elaborate ES = 0).  Rounding follows the Posit Standard 2022:
// round-to-nearest-even on the encoding, saturation at minpos / maxpos,
// NaR in -> NaR out.  Leading-zero counting reuses PACoGen's LOD (pa_LOD_N).

// value = (-1)^sign * sig * 2^(scale - F),  sig = {1, F fraction bits}, F = N-3-ES
module posit_dec #(parameter N = 16, parameter ES = 2, parameter SCW = 8) (
    input  [N-1:0]          in,
    output                  nar,
    output                  zero,
    output                  sign,
    output signed [SCW-1:0] scale,
    output [N-3-ES:0]       sig
);
    localparam F = N - 3 - ES;
    localparam LW = $clog2(N);
    wire nz = |in[N-2:0];
    assign sign = in[N-1];
    assign nar  = in[N-1] & ~nz;
    assign zero = ~in[N-1] & ~nz;
    wire [N-1:0] xin = sign ? -in : in;
    wire [N-2:0] body = xin[N-2:0];
    wire rc = body[N-2];
    wire [N-2:0] inv = rc ? ~body : body;
    wire [LW-1:0] m;                       // regime run length (1..N-1)
    pa_LOD_N #(.N(N)) lod (.in({inv, 1'b1}), .out(m));
    wire signed [SCW-1:0] k = rc ? $signed({{(SCW-LW){1'b0}}, m}) - 1 : -$signed({{(SCW-LW){1'b0}}, m});
    wire [N-2:0] rest = body << ({1'b0, m} + 1'b1);   // exponent then fraction, left aligned
    generate
        if (ES > 0) begin : g_es
            wire [ES-1:0] e = rest[N-2 -: ES];
            assign scale = (k <<< ES) + $signed({{(SCW-ES){1'b0}}, e});
        end else begin : g_noes
            assign scale = k;
        end
    endgenerate
    assign sig = {1'b1, rest[N-2-ES -: F]};
endmodule

module posit_mul_own #(parameter N = 16, parameter ES = 2) (
    input  [N-1:0] a,
    input  [N-1:0] b,
    output [N-1:0] p
);
    localparam F = N - 3 - ES;
    localparam integer MAXSC = (N - 2) << ES;
    localparam SCW = $clog2(MAXSC + 1) + 3;    // holds +-2*MAXSC+1
    wire na, za, sa, nb, zb, sb;
    wire signed [SCW-1:0] ea, eb;
    wire [F:0] ma, mb;
    posit_dec #(.N(N), .ES(ES), .SCW(SCW)) da (.in(a), .nar(na), .zero(za), .sign(sa), .scale(ea), .sig(ma));
    posit_dec #(.N(N), .ES(ES), .SCW(SCW)) db (.in(b), .nar(nb), .zero(zb), .sign(sb), .scale(eb), .sig(mb));
    wire [2*F+1:0] P = ma * mb;
    wire ovf = P[2*F+1];
    wire signed [SCW-1:0] sc = ea + eb + $signed({{(SCW-1){1'b0}}, ovf});
    wire [2*F:0] fr = ovf ? P[2*F:0] : {P[2*F-1:0], 1'b0};
    wire [N-1:0] pe;
    posit_encode #(.N(N), .ES(ES), .FW(2*F+1), .SCW(SCW)) enc (.sign(sa ^ sb), .scale(sc), .frac(fr), .sticky(1'b0), .p(pe));
    assign p = (na | nb) ? {1'b1, {(N-1){1'b0}}} : ((za | zb) ? {N{1'b0}} : pe);
endmodule

module posit_add_own #(parameter N = 16, parameter ES = 2) (
    input  [N-1:0] a,
    input  [N-1:0] b,
    output [N-1:0] p
);
    localparam F = N - 3 - ES;
    localparam integer MAXSC = (N - 2) << ES;
    localparam SCW = $clog2(MAXSC + 1) + 3;
    localparam M = F + 5;                 // {sig(F+1), 3 guard bits, sticky}
    localparam LZW = $clog2(M + 1);
    wire na, za, sa, nb, zb, sb;
    wire signed [SCW-1:0] ea, eb;
    wire [F:0] ma, mb;
    posit_dec #(.N(N), .ES(ES), .SCW(SCW)) da (.in(a), .nar(na), .zero(za), .sign(sa), .scale(ea), .sig(ma));
    posit_dec #(.N(N), .ES(ES), .SCW(SCW)) db (.in(b), .nar(nb), .zero(zb), .sign(sb), .scale(eb), .sig(mb));

    wire a_ge = (ea > eb) || ((ea == eb) && (ma >= mb));
    wire signed [SCW-1:0] eL = a_ge ? ea : eb, eS = a_ge ? eb : ea;
    wire [F:0] mL = a_ge ? ma : mb, mS = a_ge ? mb : ma;
    wire sL = a_ge ? sa : sb;
    wire sub = sa ^ sb;
    wire [SCW-1:0] d = eL - eS;                         // >= 0
    wire [LZW:0] dc = (d > M + 1) ? (M + 1) : d[LZW:0];
    wire [F+3+M+1:0] ext = {mS, 3'b000, {(M + 1){1'b0}}} >> dc;
    wire [F+3:0] alS = ext[F+3+M+1 -: F+4];
    wire stS = |ext[M:0];
    wire [M-1:0] AL = {mL, 3'b000, 1'b0};
    wire [M-1:0] AS = {alS, stS};
    wire [M:0] R = sub ? ({1'b0, AL} - {1'b0, AS}) : ({1'b0, AL} + {1'b0, AS});
    wire rzero = ~(|R);
    wire [LZW-1:0] lz;
    pa_LOD_N #(.N(M + 1)) lod (.in(R), .out(lz));
    wire [M:0] Rn = R << lz;
    wire signed [SCW-1:0] sc = eL + 1 - $signed({{(SCW-LZW){1'b0}}, lz});
    wire [N-1:0] pe;
    posit_encode #(.N(N), .ES(ES), .FW(M), .SCW(SCW)) enc (.sign(sL), .scale(sc), .frac(Rn[M-1:0]), .sticky(1'b0), .p(pe));
    assign p = (na | nb) ? {1'b1, {(N-1){1'b0}}} :
               za ? b : zb ? a :
               rzero ? {N{1'b0}} : pe;
endmodule
