
#include <Servo.h>

Servo servo1;
Servo servo2;

const int SERVO1_PIN = 9;
const int SERVO2_PIN = 10;

int angle1 = 90;
int angle2 = 90;

String input = "";

void setup() {

    Serial.begin(115200);

    servo1.attach(SERVO1_PIN);
    servo2.attach(SERVO2_PIN);

    servo1.write(angle1);
    servo2.write(angle2);

    Serial.println("Arduino Ready");
}

void loop() {

    while (Serial.available()) {

        char c = Serial.read();

        if (c == '\n') {

            int comma = input.indexOf(',');

            if (comma > 0) {

                int a = input.substring(0, comma).toInt();
                int b = input.substring(comma + 1).toInt();

                // Safety limits
                a = constrain(a, 45, 135);
                b = constrain(b, 45, 135);

                angle1 = a;
                angle2 = b;

                servo1.write(angle1);
                servo2.write(angle2);

                Serial.print("Servo 1: ");
                Serial.print(angle1);

                Serial.print(" | Servo 2: ");
                Serial.println(angle2);
            }

            input = "";
        }

        else if (c != '\r') {

            if (input.length() < 20) {
                input += c;
            }
            else {
                input = "";
            }
        }
    }
}

