--  The tests of the skeleton unit: known answers, with the contracts
--  checked at run time. The exit status is 1 when a test fails.

with Ada.Command_Line;
with Ada.Text_IO;
with Symbolon;

procedure Symbolon_Tests is
   Failures : Natural := 0;

   procedure Check (Name : String; Ok : Boolean) is
   begin
      if Ok then
         Ada.Text_IO.Put_Line ("pass: " & Name);
      else
         Ada.Text_IO.Put_Line ("FAIL: " & Name);
         Failures := Failures + 1;
      end if;
   end Check;

begin
   Check ("Next (0) = 1", Symbolon.Next (0) = 1);
   Check ("Next (41) = 42", Symbolon.Next (41) = 42);
   Check ("Next (Natural'Last - 1) = Natural'Last",
          Symbolon.Next (Natural'Last - 1) = Natural'Last);
   if Failures > 0 then
      Ada.Command_Line.Set_Exit_Status (Ada.Command_Line.Failure);
   end if;
end Symbolon_Tests;
