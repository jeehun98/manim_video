# 제작 기준
확정 대본 20문장, 124초, 1920×1080 30fps. 음원 미제공으로 무음.
q=1 on (0,π), -1 on (π,2π), jump values 0.
S_N=(4/π)Σ_{k=1}^N sin((2k−1)x)/(2k−1).
e_k=sin((2k−1)x)/√π, c_k=4/(√π(2k−1)); this is an orthonormal sequence, not a claimed complete basis for all L².
E_N=||q−S_N||²=2π−Σ_{k≤N}|c_k|². Coefficient squares sum to 2π.
S_N continuous; convergence is in L², not uniform. Gibbs overshoot persists.
C([0,2π]) uses the L² norm here, not the supremum norm; its completion is L²([0,2π]) modulo equality almost everywhere.
Space diagrams are schematic: screen distance does not represent actual L² distance.
Generic Cauchy result requires orthonormality and square-summable coefficients, not completeness.
Hilbert definition: complete for the norm induced by its inner product. Finite-dimensional inner product spaces are also Hilbert.
L² elements are classes of measurable square-integrable functions. Different representatives at one point have zero distance.
Projection is onto a closed linear subspace. Full orthogonal expansion requires a complete orthonormal basis.
Sources checked: NIST DLMF §1.18(i),(ii), https://dlmf.nist.gov/1.18 ; Atlas hilbert-space context.
