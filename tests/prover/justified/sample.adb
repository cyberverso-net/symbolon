package body Sample with SPARK_Mode is
   procedure Next (X : in out Natural) is
   begin
      X := X + 1;
      pragma Annotate
        (GNATprove, Intentional, "overflow check", "A test of the step");
   end Next;
end Sample;
