#include <Servo.h>

Servo sorterServo;  // മാലിന്യത്തെ തള്ളിയിടുന്ന സെർവോ മോട്ടോർ

// മോട്ടോറിന്റെ ആംഗിളുകൾ (മെഷീന്റെ ഡിസൈൻ അനുസരിച്ച് മാറ്റാവുന്നതാണ്)
int centerPos = 90;     // സാധാരണ നിൽക്കുന്ന പൊസിഷൻ (Neutral)
int plasticPos = 30;    // പ്ലാസ്റ്റിക് ബിന്നിന്റെ ദിശ
int paperPos = 150;     // പേപ്പർ ബിന്നിന്റെ ദിശ
int biowastePos = 180;  // ജൈവമാലിന്യ ബിന്നിന്റെ ദിശ

void setup() {
  Serial.begin(9600);          // പൈത്തൺ കോഡുമായി കണക്ട് ചെയ്യാനുള്ള വേഗത
  sorterServo.attach(9);       // Servo Motor-ന്റെ Signal പിൻ Arduino Pin 9-ൽ
  sorterServo.write(centerPos); // തുടക്കത്തിൽ മോട്ടോർ നടുവിൽ നിൽക്കുന്നു
}

void loop() {
  // ലാപ്ടോപ്പിലെ Python AI-യിൽ നിന്ന് സിഗ്നൽ വരുന്നുണ്ടോ എന്ന് പരിശോധിക്കുന്നു
  if (Serial.available() > 0) {
    char command = Serial.read();

    if (command == 'P') {
      // Plastic കണ്ടെത്തിയാൽ
      sorterServo.write(plasticPos);
      delay(1500);                  // മാലിന്യം ബിന്നിൽ വീഴാൻ 1.5 സെക്കൻഡ് കാക്കുന്നു
      sorterServo.write(centerPos); // തിരികെ പഴയ പൊസിഷനിലേക്ക് വരുന്നു
    }
    else if (command == 'A') {
      // Paper കണ്ടെത്തിയാൽ
      sorterServo.write(paperPos);
      delay(1500);
      sorterServo.write(centerPos);
    }
    else if (command == 'B') {
      // Biowaste കണ്ടെത്തിയാൽ
      sorterServo.write(biowastePos);
      delay(1500);
      sorterServo.write(centerPos);
    }
  }
}
