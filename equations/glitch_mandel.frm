; Mandelbrot-like but with bit-rot aesthetic
Glitch_Mandel {
  z = 0
  c = pixel + (p1 + i*p2)*0.1
  :
  z = z*z + c
  |z| <= 2
}