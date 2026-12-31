package body Sample with SPARK_Mode is
   function Next (X : Natural) return Natural is
   begin
      pragma Assume (X < Natural'Last);
      return X + 1;
   end Next;
end Sample;
