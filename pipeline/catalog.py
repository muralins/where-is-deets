"""The Where is Deets? content catalog: 22 Costa Rica forest seek-and-find scenes.

Regions covered: Arenal (7), La Fortuna (8), Monteverde (7).
Counts vary 6-8 for difficulty variety.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Scene:
    id: str
    title: str
    theme: str          # arenal | la-fortuna | monteverde
    fry_count: int      # kept as fry_count for pipeline/JSON compatibility (number of hidden Deets)
    brief: str


SCENES = [
    # --- Arenal (7) ---
    Scene("arenal-volcano-lava-trail", "Arenal Volcano Lava Trail", "arenal", 6,
        "Photorealistic lush Costa Rica rainforest trail at the base of Arenal Volcano, "
        "dark volcanic basalt boulders covered in bright green moss, giant ferns, tropical "
        "broadleaf plants, towering Arenal Volcano cone rising into soft mist in the background, "
        "dappled afternoon sunlight filtering through dense canopy."),
    Scene("arenal-hanging-bridges", "Arenal Hanging Bridges", "arenal", 7,
        "Photorealistic high suspension bridge stretching across a deep emerald rainforest "
        "ravine near Arenal, Costa Rica, lush jungle canopy below, tangled vines, bromeliads, "
        "epiphytes on giant trunks, misty volcano silhouette in the distance, rich natural light."),
    Scene("arenal-lake-overlook", "Arenal Lake Overlook", "arenal", 6,
        "Photorealistic scenic rainforest hillside overlooking shimmering Lake Arenal and the "
        "volcano in Costa Rica, framing of wild heliconia flowers, palm fronds, mossy branches, "
        "distant blue-green water and rolling forested hills under bright tropical sky."),
    Scene("arenal-hot-springs-jungle", "Arenal Hot Springs Jungle", "arenal", 7,
        "Photorealistic natural volcanic hot springs nestled in dense Arenal rainforest, "
        "steaming turquoise mineral pools, smooth river stones, red ginger and bird-of-paradise "
        "blooms, overhanging palms and ferns, warm golden sunlight through mist."),
    Scene("arenal-canopy-walkway", "Arenal Canopy Walkway", "arenal", 6,
        "Photorealistic elevated forest walkway winding among giant ceiba and fig trees in "
        "Arenal, Costa Rica, rich layers of leaves, hanging lianas, colorful toucan perched "
        "on a branch, sunbeams cutting through the humid rainforest air."),
    Scene("arenal-observatory-ridge", "Arenal Observatory Ridge", "arenal", 7,
        "Photorealistic lush ridge trail at Arenal Observatory, vibrant tropical foliage, "
        "wild ginger, dense bamboo, distant emerald valleys and volcanic peaks, "
        "crisp natural daylight with deep forest shadows."),
    Scene("arenal-bamboo-fern-grove", "Arenal Bamboo & Fern Grove", "arenal", 6,
        "Photorealistic towering green bamboo grove and giant prehistoric tree ferns in "
        "Arenal rainforest, mossy forest floor, winding dirt footpath, bright sunbeams "
        "piercing through the tall bamboo stalks."),

    # --- La Fortuna (8) ---
    Scene("la-fortuna-waterfall-basin", "La Fortuna Waterfall Basin", "la-fortuna", 8,
        "Photorealistic towering 70-meter La Fortuna Waterfall plunging down a sheer "
        "emerald moss-covered cliff into a swirling turquoise jungle pool, giant boulders, "
        "lush ferns and tropical trees framing the canyon, mist rising in sunlight."),
    Scene("la-fortuna-rainforest-river", "La Fortuna Rainforest River", "la-fortuna", 6,
        "Photorealistic crystal-clear Costa Rica rainforest river in La Fortuna winding over "
        "smooth river boulders, dense overhanging palms, elephant-ear plants, mossy logs, "
        "bright dappled sunlight sparkling on the water."),
    Scene("la-fortuna-sloth-sanctuary", "La Fortuna Sloth Sanctuary", "la-fortuna", 7,
        "Photorealistic lush riverside rainforest in La Fortuna with tall cecropia trees, "
        "tangled vines, dense emerald leaves, mossy branches, tropical blossoms, and "
        "warm filtered jungle light."),
    Scene("la-fortuna-rope-swing-lagoon", "La Fortuna Rope Swing Lagoon", "la-fortuna", 6,
        "Photorealistic hidden emerald lagoon in La Fortuna jungle with a rope swing hanging "
        "from a massive overhanging tree, clear green-blue water, mossy banks, lush ferns, "
        "sunlit forest clearing."),
    Scene("la-fortuna-cacao-coffee-forest", "La Fortuna Cacao & Coffee Forest", "la-fortuna", 7,
        "Photorealistic shaded tropical agroforestry trail in La Fortuna, lush cacao trees "
        "with colorful pods, glossy coffee bushes, broad banana leaves, rich red soil path, "
        "dappled morning sunlight."),
    Scene("la-fortuna-mist-valley", "La Fortuna Mist Valley", "la-fortuna", 6,
        "Photorealistic dramatic green canyon valley near La Fortuna, soft white morning mist "
        "drifting through steep rainforest-covered slopes, layered tropical canopy, vibrant "
        "greens and natural atmospheric depth."),
    Scene("la-fortuna-emerald-pool", "La Fortuna Emerald Pool", "la-fortuna", 7,
        "Photorealistic secluded jungle cascade feeding a crystal-clear emerald pool in "
        "La Fortuna, Costa Rica, wet dark volcanic rocks, lush moss, hanging vines, "
        "bright sunbeam illuminating the water."),
    Scene("la-fortuna-toucan-ridge", "La Fortuna Toucan Ridge", "la-fortuna", 6,
        "Photorealistic high rainforest ridge in La Fortuna with vibrant red heliconias, "
        "giant monstera leaves, mossy tree trunks, misty valley views, and golden tropical "
        "sunlight."),

    # --- Monteverde (7) ---
    Scene("monteverde-cloud-forest-reserve", "Monteverde Cloud Forest Reserve", "monteverde", 8,
        "Photorealistic dense Monteverde Cloud Forest in Costa Rica, ancient trees heavily "
        "draped in emerald moss, lichens, and bromeliads, soft ethereal cloud mist drifting "
        "along a winding forest trail, rich layered foliage."),
    Scene("monteverde-sky-walk-bridges", "Monteverde Sky Walk Bridges", "monteverde", 7,
        "Photorealistic suspension bridge high in the misty Monteverde cloud forest canopy, "
        "surrounded by moss-laden branches, ferns, and swirling white cloud forest mist, "
        "dramatic depth and lush greens."),
    Scene("monteverde-mossy-elfin-forest", "Monteverde Mossy Elfin Forest", "monteverde", 6,
        "Photorealistic windswept elfin cloud forest in Monteverde, gnarled twisted trees "
        "covered in thick vibrant green moss cushions, soft fog, delicate ferns and wild "
        "epiphytes."),
    Scene("monteverde-hummingbird-garden", "Monteverde Hummingbird Garden", "monteverde", 6,
        "Photorealistic lush cloud forest clearing in Monteverde bursting with colorful "
        "tropical blossoms, red porterweed, orchids, mossy tree trunks, and soft misty "
        "forest backdrop."),
    Scene("monteverde-strangler-fig-hollow", "Monteverde Strangler Fig Hollow", "monteverde", 7,
        "Photorealistic massive ancient hollow strangler fig tree in Monteverde cloud forest, "
        "intricate lattice of intertwined mossy roots, ferns and vines around the base, "
        "soft mist filtering through the canopy."),
    Scene("monteverde-zipline-canopy", "Monteverde Zipline Canopy", "monteverde", 7,
        "Photorealistic treetop wooden observation platform high in the Monteverde cloud "
        "forest canopy, cables stretching across misty emerald treetops, bromeliads and "
        "mossy branches all around."),
    Scene("monteverde-orchid-fern-ravine", "Monteverde Orchid & Fern Ravine", "monteverde", 6,
        "Photorealistic shaded mossy ravine in Monteverde cloud forest packed with lush "
        "tree ferns, wild orchids, a trickling clear mountain stream, mossy boulders, and "
        "soft misty light."),
]
