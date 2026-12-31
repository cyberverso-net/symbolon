--  A unit in the proof, beside the one that is not. GNATprove fails when it
--  has nothing at all to prove.
package Sample with SPARK_Mode is
   function Half (X : Natural) return Natural is (X / 2)
     with Post => Half'Result <= X;
end Sample;
