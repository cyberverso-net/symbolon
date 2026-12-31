--  A unit whose body holds a pragma Assume.
package Sample with SPARK_Mode is
   function Next (X : Natural) return Natural
     with Post => Next'Result > X;
end Sample;
