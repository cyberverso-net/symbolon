--  A unit whose body holds a justified check: the addition overflows for
--  the last value of X.
package Sample with SPARK_Mode is
   procedure Next (X : in out Natural);
end Sample;
