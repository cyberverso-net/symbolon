--  A unit that the step prove accepts.
package Sample with SPARK_Mode is
   function Half (X : Natural) return Natural is (X / 2)
     with Post => Half'Result <= X;
end Sample;
