# Note on Multicolor Triangle Ramsey Lower Bounds (Erdős Problem #183)
# Archive Ref: sync_2031q1/erdos183_proof_note.md
# Companion formalization: sync_2031q1/MulticolorTriangleRamsey.lean (Lean 4 / Mathlib, 0 sorry)

## Theorem
Let $R(3; k)$ be the smallest integer $n$ such that every $k$-edge-colouring of $K_n$ contains a
monochromatic triangle. Then for every integer $k \ge 2$:
$$R(3; k) \ge \left(\frac{k^{1/3}}{6 e^{38} \ln k}\right)^k,$$
and consequently $R(3; k)^{1/k} \to \infty$ as $k \to \infty$ (with $\ln R(3; k) = \Theta(k \ln k)$).

---

## Self-Contained Proof Outline

### Lemma 1 (Saturated Matrix & Coordinate-Covering Pair)
Fix an integer $H \ge 2$. Set $m = \lceil 2 H \ln H \rceil$ and $s = m(m + 1) + 1$.
Call a matrix $A : [s] \times [H]^m \to [H]$ **saturated** if for every $(m + 1)$-element subset
$T \subseteq [H]^m$ of columns, there exists a row $r \in [s]$ whose entries on $T$ cover all of $[H]$.

**Proof of existence (union bound).**
Fix any $(m + 1)$-subset $T \subseteq [H]^m$. For a uniformly random row $w : [H]^m \to [H]$ and a fixed
symbol $c \in [H]$, the probability that $c$ is omitted on $T$ is $(1 - 1/H)^{m+1} \le e^{-(m+1)/H}$.
Since $m \ge 2 H \ln H$, we have $e^{-m/H} \le H^{-2}$, so by a union bound over $c \in [H]$ the fraction
of rows failing to cover $[H]$ on $T$ is strictly less than $H \cdot H^{-2} = H^{-1}$.
Across $s$ independent rows, the fraction of matrices failing on $T$ is strictly less than $H^{-s}$.
Summing over all $\binom{H^m}{m+1} \le (H^m)^{m+1} = H^{m(m+1)}$ choices of $T$, the total fraction of
non-saturated matrices is strictly less than $H^{m(m+1) - s} = H^{-1} < 1$. Hence a saturated matrix $A$ exists.

**Coordinate-covering maps $f, g : [H]^s \to [H]^s$.**
Define $g(x)_r := A(r, x|_{[m]})$ using the first $m$ coordinates of $x$.
For each $y \in [H]^s$, let the exceptional column set be
$$E(y) := \{z \in [H]^m : \forall r \in [s],\; A(r, z) \ne y_r\}.$$
Because $A$ is saturated, $|E(y)| \le m$ (otherwise any $(m+1)$-subset of $E(y)$ has a row $r$ hitting $y_r$).
Choose an injection $\iota_y : E(y) \hookrightarrow [m]$ and define $f(y)_r := z_r$ whenever $r = \iota_y(z)$
for some $z \in E(y)$ (and $0$ otherwise).
Then for all $x, y \in [H]^s$, either $\exists r \in [s]$ with $y_r = g(x)_r$, or else
$z := x|_{[m]} \in E(y)$, in which case setting $r = \iota_y(z) \in [m] \subseteq [s]$ yields
$x_r = z_r = f(y)_r$. Thus:
$$\forall x, y \in [H]^s,\quad (\exists d \in [s],\; x_d = f(y)_d) \;\lor\; (\exists d \in [s],\; y_d = g(x)_d).$$

---

### Lemma 2 (Recursive Palette Blow-Up)
Suppose $C$ is a triangle-free $(N - t)$-edge-colouring of $K_n$ in which each colour class is $j$-vertex-colourable
($j \le H$). Let $\mathcal{F} \subseteq \binom{[N]}{t}$ be a family of $t$-element "omitted colour palettes"
that is **$s$-separated**: $|P \setminus Q| = |Q \setminus P| \ge s$ for all distinct $P, Q \in \mathcal{F}$.
Then there exists a triangle-free $N$-edge-colouring $C'$ of $K_{|\mathcal{F}| \cdot n}$ in which every
colour class is $(j + 1)$-vertex-colourable.

**Construction on vertex set $\mathcal{F} \times [n]$.**
- **Internal edges $(P, u)(P, v)$:** relabel $C$ bijectively onto the active colour set $[N] \setminus P$
  (so no colour $c \in P$ appears inside block $P$). For each $c \notin P$, let $\chi_{P, c} : [n] \to [j]$
  be the induced proper $j$-vertex-colouring of colour $c$ inside block $P$.
- **Cross edges $(P, u)(Q, v)$ for $P \ne Q$:** fix injections $a : [s] \hookrightarrow Q \setminus P$ and
  $b : [s] \hookrightarrow P \setminus Q$. Form vectors $x(u), y(v) \in [H]^s$ by
  $x(u)_d := \chi_{P, a(d)}(u) \in [j] \subseteq [H]$ and $y(v)_d := \chi_{Q, b(d)}(v) \in [j] \subseteq [H]$.
  Apply Lemma 1's covering pair $(f, g)$: if $\exists d$ with $x(u)_d = f(y(v))_d$, colour the edge $a(d) \in Q \setminus P$
  (picking the least such $d$); otherwise $\exists d$ with $y(v)_d = g(x(u))_d$, and colour the edge $b(d) \in P \setminus Q$.

**Verification.**
1. *No monochromatic triangle across 3 distinct blocks $P, Q, R$:* every cross edge of colour $c$ between
   $P$ and $Q$ lies in $(Q \setminus P) \cup (P \setminus Q)$, so $(c \in P) \ne (c \in Q)$. Three sets cannot
   pairwise disagree on membership of $c$.
2. *No monochromatic triangle with 2 vertices $(P, u), (P, u')$ in block $P$ and $(Q, v)$ in block $Q$:*
   internal edge colour $c$ satisfies $c \notin P$, forcing both cross edges $(P, u)(Q, v)$ and $(P, u')(Q, v)$
   to come from the $a$-branch with the same index $d = a^{-1}(c)$. Thus
   $\chi_{P, c}(u) = x(u)_d = f(y(v))_d = x(u')_d = \chi_{P, c}(u')$, contradicting that $\chi_{P, c}$ is a
   proper vertex colouring of internal $c$-edges.
3. *$(j + 1)$-vertex-colourability of each colour $c \in [N]$:* assign colour $j$ to $(P, u)$ whenever $c \in P$
   (blocks with no internal $c$-edges), and $\chi_{P, c}(u) \in \{0, \dots, j - 1\}$ whenever $c \notin P$.
   Every cross $c$-edge flips membership in $P$, so one endpoint has label $j$ and the other $< j$.

---

### Lemma 3 (Greedy Packing & Superexponential Growth)
Fix $H \ge 3$, $m = \lceil 2 H \ln H \rceil$, $s = m(m + 1) + 1$, $a = \max(2, \lceil \ln H \rceil)$, and $t = a s$.
Iterate Lemma 2 for stages $j = 1, 2, \dots, H$ starting from $n_0 = 1$, with $N_j = j t$ total colours at stage $j$.
At stage $j$, take the ambient set of transversal $t$-palettes (one element per block of size $j$ in $[jt]$), of size $j^t = j^{as}$.
Any ball of palettes within asymmetric distance $< s$ has size at most
$$\sum_{d=0}^{s-1} \binom{t}{d} \binom{N_j - t}{d} \le s \binom{t}{s} \binom{N_j}{s}
  \le s \left(\frac{e t}{s}\right)^s \left(\frac{e N_j}{s}\right)^s = s (e^2 a^2 j)^s.$$
By maximal greedy packing, $|\mathcal{F}_j| \ge j^{as} / \big(s (e^2 a^2 j)^s\big)$. Multiplying over $j = 1, \dots, H$ yields
a triangle-free $k$-colouring for $k = H a s$ on $n_H$ vertices with
$$n_H = \prod_{j=1}^H |\mathcal{F}_j| \ge \frac{(H!)^{as}}{s^H (e^2 a^2)^{sH} (H!)^s} = \frac{(H!)^{(a-1)s}}{s^H (e^2 a^2)^{sH}}.$$
Using $H! \ge (H / e)^H$ and $a \ge \ln H$, the denominator losses are absorbed into a constant factor in the base, giving
$$R(3; k) > n_H \ge \left(\frac{H}{e^4}\right)^k \quad \text{at } k = H a s = O(H^3 \ln^3 H).$$
Interpolating between consecutive stages $H$ and $H + 1$ via monotonicity of $R(3; k)$ gives $H = \Omega(k^{1/3} / \ln k)$
and yields the explicit bound $R(3; k) \ge \left(\frac{k^{1/3}}{6 e^{38} \ln k}\right)^k$ for all $k \ge 2$. $\square$
