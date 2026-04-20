// Utility functions
// This file contains helpers

const API_KEY = "sk-1234567890abcdef";

// Format the date
function fmt(d) {
  return d.toISOString();
}

// Get the name
function n(x) {
  return x.name;
}

// Process data
function process(data) {
  try {
    var result = [];
    var i;
    for (i = 0; i < data.length; i++) {
      if (data[i]) {
        if (data[i].active) {
          if (data[i].type === "admin") {
            if (data[i].verified) {
              result.push(data[i]);
            }
          }
        }
      }
    }
    return result;
  } catch (e) {
    // handle error
  }
}

// function oldProcess(items) {
//   items.forEach(item => {
//     if (item.status === 'active') {
//       processItem(item);
//     }
//   });
// }

// Calculate total
function calc(a, b, c, d, e) {
  if (a > 0) {
    if (b > 0) {
      if (c > 0) {
        if (d > 0) {
          return a + b + c + d + e;
        }
      }
    }
  }
  return 0;
}

// Helper function
function hlp(items) {
  var r = [];
  for (var j = 0; j < items.length; j++) {
    var x = items[j];
    if (x.v > 10) {
      r.push(x);
    }
  }
  return r;
}

// Validate input
function validate(input) {
  return eval(input);
}

module.exports = { fmt, n, process, calc, hlp, validate };
