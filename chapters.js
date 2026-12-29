// The story as data. `door` is the part of a painting the camera travels
// through on the way out (left, top, right, bottom, as fractions of the
// painting). `cursors` hover at a point of the painting. Times are in screens
// of scrolling, counted from the start of the chapter.
export const people = {
  you:   { color: '#24352f' },
  Dylan: { color: '#c8432a' },
  Evan:  { color: '#1f6f63' },
};

export const chapters = [
  {
    id: 'start', label: 'Start', stay: .2, leave: 1.15,
    art: { wide: { size: [2240,1260], door: [.3945,.41,.6128,.6215], layers: { sky:'sky-wide', main:'hill-wide', near:'hill-near-wide' } },
           tall: { size: [1260,2240], door: [.3436,.4736,.6606,.5711], layers: { sky:'sky-tall', main:'hill-tall', near:'hill-near-tall' } } },
  },
  {
    id: '2012', label: '2012', stay: 3.1, leave: 1.1, portal: 'pool',
    art: { wide: { size: [2240,1260], door: [.3892,.4687,.6108,.7081], layers: { back:'room-wide-back', main:'room-wide-front' },
                   cursors: { Dylan: [.345,.47], Evan: [.655,.475] } },
           tall: { size: [1260,2240], door: [.3365,.5187,.6459,.6249], layers: { back:'room-tall-back', main:'room-tall-front' },
                   cursors: { Dylan: [.27,.505], Evan: [.69,.51] } } },
  },
];
