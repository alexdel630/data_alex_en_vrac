# Notes de cours — Échauffement cinétique (échauffement aérodynamique)

> Notes de synthèse pour comprendre et utiliser le modèle `aerotherm`. Niveau ingénieur,
> orientées dimensionnement et radiométrie. Les références en fin de document permettent
> d'approfondir chaque point.

## 1. D'où vient la chaleur ?

Un corps qui se déplace vite dans l'air **ralentit** l'air à son contact : au point d'arrêt (le
nez), l'air est arrêté ; le long des parois, il est freiné dans la **couche limite** par la
viscosité. L'énergie cinétique de l'air se transforme alors en énergie interne : l'air chauffe.

Bilan d'énergie d'un écoulement adiabatique, par unité de masse :

$$
c_p T + \frac{V^2}{2} = c_p T_0 \quad\Rightarrow\quad T_0 = T\left(1 + \frac{\gamma - 1}{2} M^2\right)
$$

$T_0$ est la **température totale** (ou d'arrêt) : la température qu'atteint l'air arrêté sans
perte. Ordres de grandeur dans la stratosphère (T ≈ 217 K) :

| Mach | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| $T_0$ (°C) | −13 | 117 | 333 | 636 | 1 027 | 1 504 |

La croissance en $M^2$ explique pourquoi l'échauffement est négligeable en subsonique et devient
dimensionnant au-delà de Mach 2.

## 2. Température de récupération

Le long d'une paroi, l'air n'est pas arrêté de façon parfaitement adiabatique : la conduction
dans la couche limite évacue une partie de la chaleur vers l'extérieur. Une paroi isolée
(adiabatique) atteint la **température de récupération** :

$$
T_r = T\left(1 + r\,\frac{\gamma - 1}{2} M^2\right), \qquad
r \approx \sqrt{Pr} \approx 0{,}84 \text{ (laminaire)}, \quad r \approx Pr^{1/3} \approx 0{,}89 \text{ (turbulent)}
$$

- Au **point d'arrêt**, $r = 1$ : la paroi tend vers $T_0$.
- Sur les **surfaces latérales**, la paroi tend vers $T_r$, un peu plus basse.

**Point clé pour le transitoire** : le flux convectif s'écrit

$$
q_{conv} = h\,(T_r - T_p)
$$

Il est **positif** (la paroi chauffe) tant que $T_p < T_r$, et **négatif** (la paroi refroidit)
quand $T_r$ chute sous $T_p$, par exemple après une décélération. C'est le même mécanisme qui
explique la montée et la descente en température.

## 3. Le coefficient d'échange $h$ : la vraie difficulté

$T_r$ dit **vers quelle température** tend la paroi ; $h$ dit **à quelle vitesse** elle y va.
$h$ dépend de l'état de la couche limite (laminaire ou turbulente), de la masse volumique de
l'air (donc de l'altitude), de la vitesse et de la géométrie.

### 3.1 Plaque plane : méthode de la température de référence (Eckert)

Les corrélations incompressibles de plaque plane restent valables en compressible si l'on évalue
les propriétés de l'air à une **température de référence** $T^*$ :

$$
\frac{T^*}{T_e} = 1 + 0{,}032\,M_e^2 + 0{,}58\left(\frac{T_p}{T_e} - 1\right)
$$

puis, avec $Re_x^* = \rho^* V x / \mu^*$ :

| Couche limite | Nombre de Stanton |
|---|---|
| Laminaire | $St^* = 0{,}332\,(Re_x^*)^{-1/2}\,Pr^{-2/3}$ |
| Turbulente | $St^* = 0{,}0296\,(Re_x^*)^{-1/5}\,Pr^{-2/3}$ |

et $h = St^*\,\rho^*\,c_p\,V$.

Conséquences pratiques :
- $h$ **décroît** avec la distance $x$ au bord d'attaque : l'avant d'un fuselage chauffe plus vite
  que l'arrière.
- La **turbulence** multiplie $h$ par 3 à 10 par rapport au laminaire : la position de la
  transition (critère $Re_x \approx 5\cdot10^5$, très incertain) est souvent le premier facteur
  d'incertitude. Hypothèse prudente : tout turbulent.
- $h$ est proportionnel à $\rho$ (à la puissance 0,8 en turbulent) : à vitesse égale, on chauffe
  beaucoup plus vite **à basse altitude**.

### 3.2 Point d'arrêt : Fay-Riddell

Au nez (sphère de rayon $R_n$), l'écoulement est d'abord ralenti par un **choc droit**, puis
arrêté. La formule de Fay et Riddell (1958), ici en gaz parfait (sans dissociation, $Le = 1$) :

$$
q = 0{,}763\,Pr^{-0{,}6}\,(\rho_w\mu_w)^{0{,}1}(\rho_e\mu_e)^{0{,}4}\sqrt{\frac{du_e}{dx}}\;c_p\,(T_0 - T_p),
\qquad \frac{du_e}{dx} = \frac{1}{R_n}\sqrt{\frac{2(p_e - p_\infty)}{\rho_e}}
$$

où l'indice $e$ désigne l'air au point d'arrêt derrière le choc ($p_e$ = pression de Pitot,
$T_e = T_0$) et $w$ l'air à la température de paroi. Le gradient de vitesse vient de la théorie
newtonienne.

**Résultat à retenir** : $q \propto 1/\sqrt{R_n}$. Un nez **pointu chauffe plus** qu'un nez
émoussé : c'est pour cela que les corps de rentrée sont arrondis.

### 3.3 Point d'arrêt hypersonique : Sutton-Graves

Forme simplifiée très utilisée au-delà de Mach 5 (paroi froide, air terrestre, unités SI) :

$$
q = 1{,}7415\cdot10^{-4}\,\sqrt{\frac{\rho_\infty}{R_n}}\,V^3
$$

corrigée pour une paroi chaude par le facteur $(1 - h_w/h_0) \approx (1 - T_p/T_0)$. Le $V^3$
montre la sensibilité extrême à la vitesse.

## 4. La paroi : stocker, conduire, rayonner

### 4.1 Bilan à la surface

$$
\underbrace{h\,(T_r - T_s)}_{\text{convection}} \;-\; \underbrace{\varepsilon\sigma\,(T_s^4 - T_{env}^4)}_{\text{rayonnement}}
\;=\; \text{flux qui entre dans la paroi}
$$

Le **rayonnement** limite la température : à l'équilibre, une paroi très émissive reste sous
$T_r$. L'effet est faible vers 400 K et devient dominant au-delà de 1 000 K (protections
thermiques « radiatives »).

### 4.2 Paroi mince ou épaisse : le nombre de Biot

$$
Bi = \frac{h\,e}{k}
$$

- $Bi < 0{,}1$ (tôle d'aluminium) : la paroi est **isotherme**. Bilan :
  $\rho c_p e\,\frac{dT}{dt} = q_{conv} - q_{ray}$. Temps de réponse $\tau = \rho c_p e / h$
  (typiquement quelques dizaines de secondes).
- $Bi > 0{,}1$ (composite, peinture épaisse, isolant) : la **surface** est beaucoup plus chaude
  que le cœur pendant les montées rapides. Il faut résoudre la conduction dans l'épaisseur :
  $\rho c_p \frac{\partial T}{\partial t} = k \frac{\partial^2 T}{\partial y^2}$.
  **C'est critique pour la radiométrie**, qui voit la surface, pas la moyenne.

### 4.3 Inertie thermique et descente

Une paroi lourde ou peu conductrice **retarde** la montée **et** la descente : après une
décélération, elle reste chaude plus longtemps, ce qui prolonge sa signature infrarouge.

## 5. Domaines de validité

| Régime | Ce qui change | Traitement simplifié |
|---|---|---|
| Subsonique (M < 0,8) | Échauffement de quelques degrés | Convection forcée classique |
| Transsonique (0,8 – 1,2) | Chocs instables, décollements | Corrélations avec incertitude accrue |
| Supersonique (1,2 – 5) | Domaine nominal | Eckert, Fay-Riddell |
| Hypersonique bas (5 – 6) | Gaz réel naissant ($T_0$ > 1 300 K) | Sutton-Graves, prudence |
| Hypersonique (> 6) | Dissociation, interactions choc/couche limite, ablation | **Hors modèle simple** : CFD ou méthodes dédiées |

Autres limites des méthodes simples : interactions choc/couche limite (entrées d'air, gouvernes),
incidence élevée, écoulements tridimensionnels (bords d'attaque en flèche, cônes), propriétés
des matériaux variables avec la température.

## 6. Ordres de grandeur pour vérifier un calcul

| Cas | Valeur typique citée |
|---|---|
| Concorde, Mach 2,02, croisière | Nez ≈ 127 °C, fuselage ≈ 90 à 100 °C |
| SR-71, Mach 3,2 | Revêtement ≈ 260 à 320 °C, points chauds plus élevés |
| Temps de réponse d'une tôle alu de 2 mm à Mach 3, 20 km | Quelques dizaines de secondes |

Ces valeurs, très diffusées, sont des ordres de grandeur sans conditions de mesure précises :
elles servent à détecter une erreur grossière, pas à valider finement un modèle.

## 7. Du thermique à la radiométrie

La luminance propre d'une surface grise dans une bande $[\lambda_1, \lambda_2]$ :

$$
L = \varepsilon \int_{\lambda_1}^{\lambda_2} B_\lambda(T_s)\,d\lambda
$$

En MWIR (≈ 4,25 µm), $L$ varie localement comme $T^n$ avec $n = x/(1 - e^{-x})$ et
$x = hc/(\lambda k T)$ : $n \approx 8{,}5$ à 400 K, $6{,}8$ à 500 K, $5{,}6$ à 600 K. **10 K d'erreur sur
$T_s$ donnent donc ≈ 21 % d'erreur sur la luminance à 400 K, ≈ 14 % à 500 K**. D'où l'exigence de précision
sur la température de surface, et l'importance d'utiliser **la même émissivité** dans le calcul
thermique et dans le calcul radiométrique.

## Pour aller plus loin

**Livres de référence**
- J. D. Anderson, *Hypersonic and High-Temperature Gas Dynamics*, AIAA — chapitres sur les
  couches limites visqueuses et l'échauffement aérodynamique (méthode de la température de
  référence, point d'arrêt).
- J. J. Bertin, *Hypersonic Aerothermodynamics*, AIAA — nombreux exercices numériques (utilisés
  dans la documentation de `pygasflow`).
- F. P. Incropera et al., *Fundamentals of Heat and Mass Transfer*, Wiley — conduction
  transitoire, nombre de Biot, rayonnement.

**Articles d'origine**
- E. R. G. Eckert (1955), *Engineering relations for friction and heat transfer to surfaces in
  high velocity flow*, J. Aeronautical Sciences.
- J. A. Fay, F. R. Riddell (1958), *Theory of stagnation point heat transfer in dissociated air*,
  J. Aeronautical Sciences.
- K. Sutton, R. A. Graves (1971), *A general stagnation-point convective-heating equation for
  arbitrary gas mixtures*, NASA TR R-376.

**Cours en ligne**
- NPTEL, *Hypersonic Aerodynamics* (IIT) : cours libre avec notes téléchargeables, couvrant la
  méthode de la température de référence, la transition, la couche limite turbulente et
  l'échauffement aérodynamique — <https://archive.nptel.ac.in/courses/101/103/101103003>.
- Documentation de la bibliothèque `pygasflow` (module `atd`), avec des exemples tirés de
  Bertin — <https://pygasflow.readthedocs.io/>.
