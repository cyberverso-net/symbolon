--  A unit with no SPARK_Mode, which GNATprove leaves out of the proof
--  without a failure. The addition overflows for the last value of X.
package Left_Out is
   function Next (X : Natural) return Integer is (X + 1);
end Left_Out;
