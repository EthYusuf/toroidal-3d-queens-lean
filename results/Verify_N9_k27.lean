-- Auto-generated Lean 4 formal verification certificate
-- 3D Torus Independent Queens: Q_9^3, k = 27
-- Generated: 2026-12-15 13:19:14 UTC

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
  { x := 0, y := 4, z := 3 },
  { x := 1, y := 1, z := 3 },
  { x := 1, y := 2, z := 6 },
  { x := 1, y := 5, z := 5 },
  { x := 2, y := 1, z := 0 },
  { x := 2, y := 3, z := 8 },
  { x := 2, y := 5, z := 3 },
  { x := 3, y := 1, z := 7 },
  { x := 3, y := 2, z := 2 },
  { x := 3, y := 4, z := 5 },
  { x := 3, y := 6, z := 1 },
  { x := 4, y := 1, z := 5 },
  { x := 4, y := 4, z := 1 },
  { x := 4, y := 6, z := 4 },
  { x := 5, y := 1, z := 2 },
  { x := 5, y := 2, z := 8 },
  { x := 5, y := 6, z := 0 },
  { x := 6, y := 2, z := 4 },
  { x := 6, y := 3, z := 2 },
  { x := 6, y := 5, z := 6 },
  { x := 7, y := 3, z := 6 },
  { x := 7, y := 5, z := 1 },
  { x := 7, y := 6, z := 8 },
  { x := 8, y := 0, z := 7 },
  { x := 8, y := 7, z := 1 },
  { x := 8, y := 8, z := 4 }
]

theorem record_N9_k27_count : coords.length = 27 := by decide

theorem record_N9_k27_valid : isValidPlacement 9 coords = true := by decide
