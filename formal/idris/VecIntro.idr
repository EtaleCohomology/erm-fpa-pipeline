-- Vec n a:長さ n のベクトル(n は型レベルの自然数)
data Vec : Nat -> Type -> Type where
  Nil  : Vec 0 a
  (::) : a -> Vec n a -> Vec (S n) a

-- 連結関数:長さ n と m のベクトルを連結すると、長さ n + m
append : Vec n a -> Vec m a -> Vec (n + m) a
append Nil ys = ys
append (x :: xs) ys = x :: append xs ys

-- Vec 3 Int と Vec 2 Int を連結 → Vec 5 Int(コンパイル時に保証!)
example : Vec 5 Int
example = append [1, 2, 3] [4, 5]
