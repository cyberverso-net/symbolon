package body Symbolon
  with SPARK_Mode
is

   function Next (X : Natural) return Positive is
   begin
      return X + 1;
   end Next;

end Symbolon;
