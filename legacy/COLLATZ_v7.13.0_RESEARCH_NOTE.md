# Note mathématique — UNIVERSAL_LOG v7.13.0

## 1. Portée

La v7.13 reprend la v7.12 et resserre son certificat élémentaire de comptage par cylindres de valuations 2-adiques. Elle donne une nouvelle borne explicite pour l'ensemble des entiers impairs dont l'orbite impair-à-impair accélérée ne descend jamais sous son point de départ. C'est un résultat de type « presque tous », et non une preuve de Collatz.

L'ensemble étudié est

\[
E=\{n\geq3: n\text{ impair et }S^r(n)\geq n\text{ pour tout }r\geq1\},
\qquad S(n)=\frac{3n+1}{2^{v_2(3n+1)}}.
\]

Le point fixe exceptionnel \(n=1\) est écarté; l'exclure ou l'inclure ne change pas les bornes de comptage asymptotiques.

## 2. Paramètres rationnels v7.13

On choisit

- \(\beta=158497/100000=1.58497\),
- \(z=158497/116994=\beta/(2\beta-2)\),
- \(Q=2366267/2500000=0.9465068\),
- \(\alpha=315463/500000=0.630926\).

Les tests exacts donnent :

\[
3^{100000}<2^{158497},\qquad \alpha\beta=49999939111/50000000000<1.
\]

Pour \(K_r=\sum_{i<r}v_2(3n_i+1)\), les valuations ont sous la mesure de Haar normalisée sur les impairs 2-adiques la loi géométrique \(\Pr(k=j)=2^{-j}\). Ainsi

\[
\mathbb E[z^{-k}]=\frac{1}{2z-1},\qquad
\Pr(K_r<\beta r)\leq\left(\frac{z^\beta}{2z-1}\right)^r.
\]

Le choix \(z=\beta/(2\beta-2)\) est l'optimiseur de cette borne de Chernoff pour le seuil \(\beta\). Avec \(\beta=p/d\), l'inégalité \(q<Q\), où \(q=z^\beta/(2z-1)\), se ramène à la comparaison entière exacte

\[
p^p V^d < [2(p-d)]^{p-d}(2d)^d U^d,
\quad Q=U/V.
\]

La comparaison passe sans calcul flottant. Par conséquent \(\Pr(K_r<\beta r)\leq Q^r\).

## 3. Certificat de décroissance affine

Sur un cylindre de valuations de longueur \(r\), avec \(K=\sum k_i\), on a

\[
S^r(n)=\frac{3^r n+B}{2^K},\qquad \frac{B}{2^K}\leq(3/2)^r-1.
\]

Prendre le bloc \(L=100000\). Puisque \(\beta L=158497\), le facteur de pente par bloc est \(c=3^L/2^{158497}\). La comparaison exacte

\[
2\,3^{2L}<2^{2\cdot158497}
\]
montre \(c^2<1/2\). Pour un reste \(s<L\), le facteur résiduel est

\[
\frac{3^s}{2^{\lceil\beta s\rceil}}\leq1,
\]
ce qui découle de \(\beta>\log_2 3\), lui-même certifié par \(3^{100000}<2^{158497}\). Comme \(\beta L\) est entier, la décomposition en blocs est exacte. Donc pour tout \(r\geq200000\), la pente \(3^r/2^{\lceil\beta r\rceil}\) est strictement inférieure à \(1/2\).

Avec \(h=\lceil\beta r\rceil\), un seuil suffisant exact est

\[
M_r=\left\lfloor\frac{(3/2)^r-1}{1-3^r/2^h}\right\rfloor+1.
\]

Si \(n\geq M_r\) et \(K_r\geq h\), alors \(S^r(n)<n\).

## 4. Coquilles dyadiques et comptage

Pour \(Y=2^j\), poser \(r=\lfloor\alpha j\rfloor\) et \(h=\lceil\beta r\rceil\). Le premier indice certifié est

\[
j_0=821167.
\]

Pour tout \(j\geq j_0\), on a \(r\geq200000\) et \(h\leq j\). Le seuil affine est sous \(Y\). Le code vérifie exactement les premiers exemples, et l'extension à tous les \(j\geq j_0\) utilise les inégalités uniformes ci-dessus et l'induction suivante : \(r(j+1)-r(j)\in\{0,1\}\), puisque \(0<\alpha<1\); si \(r\) augmente d'une unité, \(2(3/2)^r+1\) croît par un facteur au plus \(3/2\), alors que \(2^j\) double.

Chaque mot de valuations de somme \(K<h\) détermine exactement un cylindre impair modulo \(2^{K+1}\), qui se raffine en classes impaires modulo \(2^h\). Si \(p_r=\Pr(K_r<h)\), le nombre de ces classes raffinées est \(p_r2^{h-1}\). Chaque classe apparaît exactement \(Y/2^h\) fois dans \([Y,2Y)\). Donc

\[
\#(E\cap[Y,2Y))\leq p_r\,Y/2\leq Q^rY/2.
\]

Puisque \(r\geq\alpha j-1\) et \(0<Q<1\), on obtient

\[
\#(E\cap[1,X])=O(X^{1-\delta}),\qquad
\delta=-\alpha\log_2 Q.
\]

Numériquement,

- \(\delta_{7.13}=0.0500420371121267\ldots\),
- exposant de comptage \(1-\delta_{7.13}=0.9499579628878733\ldots\).

## 5. Comparaison des bornes

| Référence | Gain \(\delta\) | Exposant de comptage \(1-\delta\) |
|---|---:|---:|
| v7.12 élémentaire | 0.0499271086893 | 0.9500728913107 |
| v7.13 élémentaire | 0.0500420371121 | 0.9499579628879 |
| Terras, optimisation entropique classique | 0.0500444728117 | 0.9499555271883 |

La v7.13 améliore le certificat rationnel de la v7.12, mais reste légèrement moins forte que la borne entropique classique de Terras. Elle ne constitue donc pas un progrès au-delà de cette borne publiée.

Un travail distinct de Hiroyuki Nashida (prépublication 2026) annonce une amélioration stricte du comptage de type Terras et fournit une formalisation Lean 4. Le README du dépôt indique que le théorème 1 de Bugeaud (2002), cas \(g=1\), entre explicitement comme hypothèse externe; il indique également que cette hypothèse n'est pas prouvée dans le dépôt. La v7.13 ne reproduit pas ce travail.

## 6. Validation logicielle

- 11 contrôles arithmétiques v7.13 : tous réussis.
- 8 queues négatives binomiales échantillons : calculs exacts.
- 5 coquilles consécutives à partir de \(j=821167\) : certificats exacts.
- Vérificateur indépendant `verify_v713_certificate.py` : 50/50 contrôles réussis; il n'importe pas le monolithe principal.
- La suite générale v7.6.0 est passée 20/20; les tests Collatz hérités v7.12 sont passés 96/96.
- Le jeu de trajectoires de 250 000 départs et le test de première descente (124 999 départs impairs) sont conservés depuis le run complet v7.12. L'extension v7.13 a été exécutée séparément et le chemin CLI complet a été testé en mode réduit.

Le vérificateur indépendant est un programme Python standard-library, pas un assistant de preuve. Aucun certificat Lean n'est revendiqué dans cette livraison; Lean/Lake n'étaient pas installés dans l'environnement d'exécution. L'intégration CLI a été testée en mode réduit (n≤500, graphe 4 bits, périodes limitées). Deux défauts hérités dans les traces périodiques/CSV ont été corrigés : matérialisation de la fenêtre complète et union des colonnes optionnelles.

## 7. Limite mathématique

Une borne \(\#E(X)=O(X^{0.9499579\ldots})\) implique que \(E\) a densité naturelle nulle, mais n'implique pas \(E=\varnothing\). Un ensemble de densité zéro peut contenir des entiers. La conjecture de Collatz demeure ouverte; la v7.13 n'établit ni convergence pour chaque entier ni exclusion d'un cycle/divergence non trivial.

## Références

- R. Terras, “A stopping time problem on the positive integers”, *Acta Arithmetica* 30 (1976), 241–252. Notes et formulation de la borne entropique : https://w3.impa.br/~goncalves/collatznotesv7.pdf
- H. Nashida, “A strict improvement of the Terras-type bound for integers with long Collatz stopping times”, prépublication Zenodo (2026), DOI: https://doi.org/10.5281/zenodo.22986641 ; dépôt Lean : https://github.com/harappa/collatz-terras-bound-improvement
- A.-S. Elsenhans, “Numerical verification of the Collatz conjecture for billion digit random numbers”, *Research in Number Theory* (publié le 24 novembre 2026): https://doi.org/10.1007/s40993-026-00811-5 . Ce travail est une méthode de vérification numérique, pas une preuve universelle.
