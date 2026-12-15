-- Auto-generated Lean 4 formal verification certificate
-- 3D Torus Independent Queens: Q_8^3, k = 25
-- Generated: 2026-12-15 07:18:10 UTC

set_option maxHeartbeats 4000000

structure Coord3D where
  x : Nat
  y : Nat
  z : Nat
  deriving DecidableEq, BEq, Repr

def inBounds (n : Nat) (c : Coord3D) : Bool :=
  c.x < n && c.y < n && c.z < n

def modDiff (n a b : Nat) : Nat :=
  (b + n - a) % n

def attacksTorus (n : Nat) (a b : Coord3D) : Bool :=
  if a == b then true
  else
    let dx := modDiff n a.x b.x
    let dy := modDiff n a.y b.y
    let dz := modDiff n a.z b.z
    let axis :=
      (dy == 0 && dz == 0) ||
      (dx == 0 && dz == 0) ||
      (dx == 0 && dy == 0)
    let faceDiag :=
      (dz == 0 && (dx == dy || (dx + dy) % n == 0)) ||
      (dy == 0 && (dx == dz || (dx + dz) % n == 0)) ||
      (dx == 0 && (dy == dz || (dy + dz) % n == 0))
    let spaceDiag :=
      (dx == dy && dy == dz) ||
      (dx == dy && (dx + dz) % n == 0) ||
      (dx == dz && (dx + dy) % n == 0) ||
      (dy == dz && (dx + dy) % n == 0)
    axis || faceDiag || spaceDiag

def checkPairs (n : Nat) : List Coord3D -> Bool
  | [] => true
  | c :: cs => cs.all (fun other => !attacksTorus n c other) && checkPairs n cs

def isValidPlacement (n : Nat) (coords : List Coord3D) : Bool :=
  coords.all (inBounds n) && checkPairs n coords

def coords : List Coord3D := [
  { x := 0, y := 0, z := 0 },
  { x := 0, y := 1, z := 2 },
  { x := 0, y := 2, z := 4 },
  { x := 0, y := 3, z := 6 },
  { x := 1, y := 4, z := 0 },
  { x := 1, y := 5, z := 2 },
  { x := 1, y := 6, z := 4 },
  { x := 1, y := 7, z := 6 },
  { x := 2, y := 0, z := 3 },
  { x := 2, y := 2, z := 7 },
  { x := 2, y := 3, z := 5 },
  { x := 3, y := 0, z := 7 },
  { x := 3, y := 1, z := 1 },
  { x := 3, y := 2, z := 3 },
  { x := 3, y := 7, z := 5 },
  { x := 4, y := 3, z := 0 },
  { x := 4, y := 4, z := 2 },
  { x := 4, y := 5, z := 4 },
  { x := 5, y := 1, z := 0 },
  { x := 5, y := 2, z := 6 },
  { x := 5, y := 3, z := 4 },
  { x := 6, y := 6, z := 5 },
  { x := 6, y := 7, z := 7 },
  { x := 7, y := 6, z := 1 },
  { x := 7, y := 7, z := 3 }
]

theorem record_N8_k25_count : coords.length = 25 := by decide

theorem record_N8_k25_valid : isValidPlacement 8 coords = true := by decide
