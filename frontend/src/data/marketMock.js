export const marketMockData = {
  commodity: "Cotton",
  state: "Maharashtra",

  summary: {
    modalPrice: 7250,
    minPrice: 6800,
    maxPrice: 7480,
    changePercent: 2.4,
    trend: "up",
    unit: "₹ / quintal",
    updated: "12 Aug 2026",
  },

  markets: [
    {
      name: "Akola",
      district: "Akola",
      modalPrice: 7250,
      minPrice: 6800,
      maxPrice: 7480,
      changePercent: 2.4,
      trend: "up",
    },
    {
      name: "Amravati",
      district: "Amravati",
      modalPrice: 7180,
      minPrice: 6750,
      maxPrice: 7410,
      changePercent: 1.8,
      trend: "up",
    },
    {
      name: "Yavatmal",
      district: "Yavatmal",
      modalPrice: 7220,
      minPrice: 6820,
      maxPrice: 7450,
      changePercent: 0.3,
      trend: "stable",
    },
    {
      name: "Nagpur",
      district: "Nagpur",
      modalPrice: 7090,
      minPrice: 6650,
      maxPrice: 7350,
      changePercent: -1.2,
      trend: "down",
    },
  ],

  history: [
    { date: "06 Aug", price: 7040 },
    { date: "07 Aug", price: 7100 },
    { date: "08 Aug", price: 7125 },
    { date: "09 Aug", price: 7180 },
    { date: "10 Aug", price: 7200 },
    { date: "11 Aug", price: 7280 },
    { date: "12 Aug", price: 7250 },
  ],
};