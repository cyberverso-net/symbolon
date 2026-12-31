--  Symbolon: the skeleton unit created with the project. It holds one
--  function with its contract, so that every gate of the repository has
--  something to check from the first commit. The first story replaces
--  it.

package Symbolon
  with SPARK_Mode
is

   --  The successor of X.
   function Next (X : Natural) return Positive
     with Pre  => X < Natural'Last,
          Post => Next'Result = X + 1;

end Symbolon;
