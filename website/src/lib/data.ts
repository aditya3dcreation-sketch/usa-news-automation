export type Ingredient =
  | "litchi"
  | "petal"
  | "leaf"
  | "mango"
  | "salt"
  | "blacksalt"
  | "jamun"
  | "guava"
  | "chilli"
  | "ginger"
  | "jaggery"
  | "anise";

export type Breath = "petals" | "sun" | "rain" | "fire" | "snow";
export type Motif = "petals" | "rays" | "rain" | "dots" | "snow";

export type Flavour = {
  id: string;
  name: string;
  deva: string;
  season: string;
  months: string;
  style: string;
  blurb: string;
  desc: string;
  marks: string[];
  kcal: number;
  sugar: number;
  price: number;
  temp: number;
  volume: number;
  colors: {
    accent: string;
    deep: string;
    can: string;
    ink: string;
    soft: string;
    liquid: string;
    foam: string;
  };
  motif: Motif;
  breath: Breath;
  unit: string;
  notes: { title: string; text: string; color: string }[];
  ingredients: Ingredient[];
};

export const FLAVOURS: Flavour[] = [
  {
    id: "basant",
    name: "Basant",
    deva: "बसंत",
    season: "Spring",
    months: "Feb – Mar",
    style: "Rose & Litchi",
    blurb: "Petals, fizz and a soft litchi blush.",
    desc:
      "Our softest can. Damask rose steeped overnight, a ripe litchi sweetness, and a fine fizz that disappears like a spring afternoon. Made for long lunches and longer conversations.",
    marks: ["Damask rose steeped overnight", "ripe litchi sweetness", "fine fizz"],
    kcal: 48,
    sugar: 9,
    price: 120,
    temp: 4,
    volume: 330,
    colors: {
      accent: "#e0457b",
      deep: "#4a0f26",
      can: "#f06d97",
      ink: "#3a0a1d",
      soft: "#ffd6e3",
      liquid: "#f39ab4",
      foam: "#fff0f4",
    },
    motif: "petals",
    breath: "petals",
    unit: "PETALS / SEC",
    notes: [
      { title: "Rose", text: "Fresh petals, never perfume.", color: "#e0457b" },
      { title: "Litchi", text: "Juicy, floral and clean.", color: "#ffc7d6" },
      { title: "Finish", text: "Light and dry, a whisper of cardamom.", color: "#7a1f3d" },
    ],
    ingredients: ["litchi", "petal", "leaf"],
  },
  {
    id: "garmi",
    name: "Garmi",
    deva: "गर्मी",
    season: "Summer",
    months: "Apr – Jun",
    style: "Raw Mango & Mint",
    blurb: "Aam panna, but make it sparkle.",
    desc:
      "Our loudest can. Green raw mango, a cold rush of mint, roasted jeera and a pinch of salt that makes your mouth water. Brewed for the hottest afternoon of the year.",
    marks: ["Green raw mango", "cold rush of mint", "pinch of salt"],
    kcal: 52,
    sugar: 10,
    price: 120,
    temp: 3,
    volume: 330,
    colors: {
      accent: "#f0a300",
      deep: "#4d3300",
      can: "#ffc629",
      ink: "#2e2200",
      soft: "#fff0b8",
      liquid: "#f7c948",
      foam: "#fffbe6",
    },
    motif: "rays",
    breath: "sun",
    unit: "MANGOES / SEC",
    notes: [
      { title: "Mango", text: "Tart, green and sun-sharp.", color: "#ffc629" },
      { title: "Mint", text: "Cool as a cellar floor.", color: "#3fae6a" },
      { title: "Jeera", text: "Roasted, savoury, moreish.", color: "#8a5a1c" },
    ],
    ingredients: ["mango", "leaf", "salt"],
  },
  {
    id: "barsaat",
    name: "Barsaat",
    deva: "बरसात",
    season: "Monsoon",
    months: "Jul – Sep",
    style: "Jamun & Black Salt",
    blurb: "The first rain, in a can.",
    desc:
      "Our darkest can. Wild jamun picked after the first rain, a mineral hit of kala namak, and a purple finish that tastes like petrichor. Best with pakoras and a window seat.",
    marks: ["Wild jamun", "kala namak", "tastes like petrichor"],
    kcal: 44,
    sugar: 8,
    price: 130,
    temp: 5,
    volume: 330,
    colors: {
      accent: "#8a5cf0",
      deep: "#1c1036",
      can: "#4a2a8c",
      ink: "#f4eeff",
      soft: "#d9ccff",
      liquid: "#6a3aa8",
      foam: "#efe6ff",
    },
    motif: "rain",
    breath: "rain",
    unit: "JAMUNS / SEC",
    notes: [
      { title: "Jamun", text: "Inky, tart, a little astringent.", color: "#8a5cf0" },
      { title: "Black salt", text: "Mineral and gently smoky.", color: "#3b3548" },
      { title: "Petrichor", text: "Earthy, green and cooling.", color: "#7fb48a" },
    ],
    ingredients: ["jamun", "blacksalt", "leaf"],
  },
  {
    id: "sharad",
    name: "Sharad",
    deva: "शरद",
    season: "Autumn",
    months: "Oct – Nov",
    style: "Pink Guava & Chilli",
    blurb: "Sweet guava with a slow red kick.",
    desc:
      "Our liveliest can. Pink Allahabad guava, a slow bird's-eye chilli heat, and a squeeze of lime to keep it bright. The street-cart guava with chilli salt, carbonated.",
    marks: ["Pink Allahabad guava", "bird's-eye chilli heat", "squeeze of lime"],
    kcal: 50,
    sugar: 9,
    price: 130,
    temp: 4,
    volume: 330,
    colors: {
      accent: "#ef4f4f",
      deep: "#3d0d10",
      can: "#2fa36b",
      ink: "#0c2a1b",
      soft: "#ffd0c8",
      liquid: "#ff8f86",
      foam: "#fff1ee",
    },
    motif: "dots",
    breath: "fire",
    unit: "GUAVAS / SEC",
    notes: [
      { title: "Guava", text: "Musky, pink and ripe.", color: "#ff8f86" },
      { title: "Chilli", text: "A warm glow, not a fire.", color: "#ef4f4f" },
      { title: "Lime", text: "A zesty lift on the finish.", color: "#b7d84b" },
    ],
    ingredients: ["guava", "chilli", "leaf"],
  },
  {
    id: "sardi",
    name: "Sardi",
    deva: "सर्दी",
    season: "Winter",
    months: "Dec – Jan",
    style: "Ginger & Jaggery",
    blurb: "A warm hug, served cold.",
    desc:
      "Our coziest can. Fresh-pressed ginger, dark jaggery from Kolhapur, and star anise that lingers like a winter shawl. Cold in the can, warm all the way down.",
    marks: ["Fresh-pressed ginger", "dark jaggery", "star anise"],
    kcal: 56,
    sugar: 11,
    price: 140,
    temp: 6,
    volume: 330,
    colors: {
      accent: "#e08a2e",
      deep: "#151c36",
      can: "#24407c",
      ink: "#fff4e2",
      soft: "#ffe2bf",
      liquid: "#c9822f",
      foam: "#fff4e4",
    },
    motif: "snow",
    breath: "snow",
    unit: "GINGERS / SEC",
    notes: [
      { title: "Ginger", text: "Bright, peppery heat.", color: "#e9c46a" },
      { title: "Jaggery", text: "Caramel, molasses, toffee.", color: "#9a5b1f" },
      { title: "Anise", text: "Sweet spice on the nose.", color: "#5b3a29" },
    ],
    ingredients: ["ginger", "jaggery", "anise"],
  },
];

export const N = FLAVOURS.length;

export const formatINR = (n: number) => "₹" + n.toLocaleString("en-IN");

export const pad2 = (n: number) => String(n).padStart(2, "0");
