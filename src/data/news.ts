/**
 * News content for the site.
 *
 * Everything here is SAMPLE content so the layout can be built and reviewed.
 * The automation step (RSS / API ingest) should replace these arrays with
 * real, attributed stories — keep the same shapes and the UI needs no change.
 */

export type Category =
  | "Politics"
  | "Economy"
  | "Tech"
  | "Climate"
  | "Health"
  | "Sports"
  | "Culture";

export interface Story {
  id: string;
  category: Category;
  title: string;
  dek: string;
  state?: string;
  minutes: number;
  /** Two colours used to paint the story's abstract cover art. */
  tone: [string, string];
}

export const IS_SAMPLE_CONTENT = true;

export const tickerItems: string[] = [
  "Sample: Senate committee schedules hearing on infrastructure bill",
  "Sample: Mortgage rates edge lower for third straight week",
  "Sample: Severe-weather watch issued across the central Plains",
  "Sample: Rookie quarterback sets franchise passing record",
  "Sample: New transit line opens in the Pacific Northwest",
  "Sample: Tech firms announce joint AI safety framework",
];

export const leadStory: Story = {
  id: "lead",
  category: "Politics",
  title: "A nation of fifty experiments: how states are rewriting the rulebook",
  dek: "From housing to energy, statehouses are moving faster than Washington. A look at the policies being tested coast to coast, and what they could mean for everyone else.",
  minutes: 9,
  tone: ["#b31942", "#0a3161"],
};

export const topStories: Story[] = [
  {
    id: "s1",
    category: "Economy",
    title: "Small manufacturers bet on the Midwest again",
    dek: "Reshoring is showing up in hiring data across Ohio, Michigan and Indiana.",
    state: "Ohio",
    minutes: 6,
    tone: ["#e0a526", "#7a3e00"],
  },
  {
    id: "s2",
    category: "Tech",
    title: "Inside the race to build America's next chip campus",
    dek: "Water, power and workforce: the three constraints nobody can skip.",
    state: "Arizona",
    minutes: 7,
    tone: ["#2b6cff", "#0b1033"],
  },
  {
    id: "s3",
    category: "Climate",
    title: "Coastal towns trade seawalls for living shorelines",
    dek: "Marsh restoration is cheaper than concrete — when there's room for it.",
    state: "North Carolina",
    minutes: 5,
    tone: ["#2fa37a", "#053b33"],
  },
  {
    id: "s4",
    category: "Health",
    title: "Rural hospitals try a new model to keep their doors open",
    dek: "A federal designation lets small hospitals drop inpatient beds and survive.",
    state: "Kansas",
    minutes: 6,
    tone: ["#d9574a", "#3a0d12"],
  },
  {
    id: "s5",
    category: "Sports",
    title: "College towns brace for the new conference map",
    dek: "Travel budgets, TV money and rivalries are all being redrawn.",
    state: "Texas",
    minutes: 4,
    tone: ["#f06a24", "#2a1206"],
  },
  {
    id: "s6",
    category: "Culture",
    title: "The diner is back, and it's being run by a new generation",
    dek: "Young owners are reviving 24-hour counters with shorter menus.",
    state: "New Jersey",
    minutes: 5,
    tone: ["#c9a96e", "#2b2117"],
  },
];

export interface Region {
  name: string;
  states: string;
  headline: string;
  stat: string;
  statLabel: string;
  tone: [string, string];
}

export const regions: Region[] = [
  {
    name: "Northeast",
    states: "NY · MA · PA · NJ · CT · ME",
    headline: "Commuter rail ridership climbs back toward pre-2020 levels",
    stat: "11",
    statLabel: "states",
    tone: ["#0a3161", "#1f5fa8"],
  },
  {
    name: "Southeast",
    states: "FL · GA · NC · SC · TN · AL",
    headline: "Fastest-growing metros push for new water planning",
    stat: "12",
    statLabel: "states",
    tone: ["#b31942", "#e0533f"],
  },
  {
    name: "Midwest",
    states: "IL · OH · MI · MN · WI · IA",
    headline: "Farm country turns to wind leases as a second harvest",
    stat: "12",
    statLabel: "states",
    tone: ["#7a3e00", "#e0a526"],
  },
  {
    name: "Southwest",
    states: "TX · AZ · NM · OK",
    headline: "Heat-ready building codes move from proposal to practice",
    stat: "4",
    statLabel: "states",
    tone: ["#f06a24", "#8a1f0f"],
  },
  {
    name: "West",
    states: "CA · WA · OR · CO · NV · UT",
    headline: "Wildfire season planning starts earlier every year",
    stat: "11",
    statLabel: "states",
    tone: ["#2fa37a", "#0b4f6c"],
  },
];

export interface Figure {
  value: number;
  suffix: string;
  label: string;
}

/** Illustrative numbers for the "By the numbers" band (sample data). */
export const figures: Figure[] = [
  { value: 50, suffix: "", label: "States covered every day" },
  { value: 1200, suffix: "+", label: "Stories indexed this week" },
  { value: 24, suffix: "/7", label: "Automated newsroom feed" },
  { value: 3, suffix: " min", label: "Average time to publish" },
];
