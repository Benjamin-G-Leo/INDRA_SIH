export const lifecycle = ['Detected', 'Verified', 'Acknowledged', 'Assigned', 'Responding', 'Resolved'] as const

export const filterOptions = {

  state: ['all', 'Andaman and Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chandigarh', 'Chhattisgarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand', 'Karnataka', 'Kerala', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh', 'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Puducherry', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'],

  district: ['all'],

  eventType: [

  'all',

  'Heatwave',

  'Heavy Rainfall',

  'Very Heavy Rainfall',

  'Extremely Heavy Rainfall',

  'Cyclone',

  'Extreme Wind',

  'Strong Surface Winds',

  'Flood',

  'Thunderstorm',

  'Lightning',

  'Thunderstorm & Lightning',

  'Hailstorm',

  'Dust Storm',

  'Dust-Raising Winds',

  'Squall',

  'Hot Day',

  'Hot & Humid',

  'Warm Night',

  'Cold Wave',

  'Cold Day',

  'Fog',

  'Ground Frost',

  'Heavy Snowfall',

  'Avalanche',

  'Landslide',

  'Earthquake',

  'Tsunami'

],

  severity: ['all', 'critical', 'high', 'moderate', 'low'],

  dataSource: ['all', 'IMD API', 'Citizen reports', 'Satellite feed', 'Weather API', 'Public posts', 'Lightning API'],

}

