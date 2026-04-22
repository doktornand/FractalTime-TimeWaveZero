; Standard Julia set
Julia {
  z = pixel
  c = p1 + flip(p2)
  :
  z = z*z + c
  |z| <= 4
}