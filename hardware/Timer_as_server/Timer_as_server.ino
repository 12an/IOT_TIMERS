
#include <math.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <TimeLib.h>
#include <WiFi.h>
#include <esp_wifi.h>
#include <ArduinoJson.h>

#include "proto_message.pb.h"
#include "pb_common.h"
#include "pb.h"
#include "pb_encode.h"

#define configMAX_PRIORITIES 10
SemaphoreHandle_t USBSemaphore = NULL;


#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define LED_BUILTIN 3

// WIFI acces point
const char* ssid = "Vispero_Timers";
const char* password = "Vispero_Timers1";
bool Dedicate_Network_Avaible = false;







//wifi network config
IPAddress subnet(255, 255, 255, 0);
IPAddress gateway(192, 168, 1, 1);
IPAddress primaryDNS(192, 168, 1, 1);
IPAddress secondaryDNS(0, 0, 0, 0);

//wifi client
const char* host = "192.168.1.5";
const uint16_t port = 9525;



// define two tasks for Blink & AnalogRead
void TaskNotificationLed( void *pvParameters );
void TaskTimerFolow( void *pvParameters );
void TaskClientManagement( void *pvParameters );
void TaskDisplay( void *pvParameters );
void TaskScanNetwork( void *pvParameters );
void TaskConectedWifi(void *pvParameters);
void USB_Serial_Printl(String  text);
void TaskUSBSerialMacAdress(void *pvParameters);

time_t time_counting = 0;



//name of the device, unique for each one
const char* MyHostName = "Timer_4";
const unsigned int Device_ID = 4; //this is the identifier of the device to make the mix Timer_ + str(Device_ID)
uint8_t MAC_Address[] = {0x34, 0x43, 0x4A, 0x1D, 0x4A, 0xD4};
IPAddress local_IP(192, 168, 1, 6);



// the setup function runs once when you press reset or power the board
void setup() {
    // config wifi device
   WiFi.setHostname(MyHostName);
   WiFi.mode(WIFI_STA);
   WiFi.disconnect();
   esp_wifi_set_mac(WIFI_IF_STA, MAC_Address);

    // initialize serial communication at 9600 bits per second:
  Serial.begin(9600);

  // Now set up two tasks to run independently.
  xTaskCreate(
    TaskNotificationLed
    ,  "TaskNotificationLed"   // A name just for humans
    ,  2000  // This stack size can be checked & adjusted by reading the Stack Highwater
    ,  NULL
    ,  7  // Priority, with 3 (configMAX_PRIORITIES - 1) being the highest, and 0 being the lowest.
    ,  NULL );

  xTaskCreate(
    TaskTimerFolow
    ,  "TaskTimerFolow"
    ,  1200  // Stack size
    ,  NULL
    ,  9  // Priority
    ,  NULL );

      xTaskCreate(
    TaskScanNetwork
    ,  "TaskScanNetwork"
    ,  10200  // Stack size
    ,  NULL
    ,  4  // Priority
    ,  NULL );

      xTaskCreate(
    TaskClientManagement
    ,  "TaskClientManagement"
    ,  16200  // Stack size
    ,  NULL
    ,  7  // Priority
    ,  NULL );

    xTaskCreate(
    TaskDisplay
    ,  "TaskDisplay"
    ,  10200  // Stack size
    ,  NULL
    ,  7  // Priority
    ,  NULL );

    xTaskCreate(
    TaskConectedWifi
    ,  "TaskConectedWifi"
    ,  5200  // Stack size
    ,  NULL
    ,  5  // Priority
    ,  NULL );

    xTaskCreate(
    TaskUSBSerialMacAdress
    ,  "TaskUSBSerialMacAdress"
    ,  3200  // Stack size
    ,  NULL
    ,  2  // Priority
    ,  NULL );

  USBSemaphore = xSemaphoreCreateBinary();
  if( USBSemaphore != NULL ){
    xSemaphoreGive( USBSemaphore );
  }
  else{
    //no created semaphore
  }


}

void loop()
{

}

/*--------------------------------------------------*/
/*---------------------- Tasks ---------------------*/
/*--------------------------------------------------*/

void TaskNotificationLed(void *pvParameters)  // This is a task.
{
  (void) pvParameters;

/*
  TaskNotificationLed
  If we have the time up to specific amount, we need to create a notification 
  based in a led. that well go outside.
*/

  // initialize digital notification on pin 27 as an output.
  pinMode(27, OUTPUT);
  digitalWrite(27, LOW);

  for (;;) // A Task shall never return or exit.
  {
    // the time had reached out we need to notifi
    if(hour(time_counting)>=2){
      vTaskDelay( 500 / portTICK_PERIOD_MS ); // wait for half second
      digitalWrite(27, HIGH);
    }
    vTaskDelay( 500 / portTICK_PERIOD_MS ); // wait for half second
    digitalWrite(27, LOW);
  }
}

void TaskTimerFolow(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
  TaskTimerFolow
  folow the time the counting time. and activate diferents events.
*/

  setTime(0,0,0,0,1,2024);
  for (;;)
  {
    vTaskDelay(1000 / portTICK_PERIOD_MS );  // wait for a second
    if(hour(time_counting)<24){
    time_counting = now();
    }
  }
}

void TaskDisplay(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
  TaskDisplay
  presentar titulo, tiempo y mac adress, en un intervalo de 3 segundos y 1.5 segundos
*/
// Declaration for an SSD1306 display connected to I2C (SDA, SCL pins)
  Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);
  for (;;){
    if(display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) { // Address 0x3D for 128x64
      for (;;)
      {
        display.clearDisplay();
        //Nombre Title
        display.setTextSize(2);
        display.setTextColor(WHITE);
        display.setCursor(2, 2);
        display.println("VISPERO");

        display.setTextSize(1);
        display.setTextColor(WHITE);
        display.setCursor(SCREEN_WIDTH/2 + 30, 10);
        display.println("TIMER");
        //hora
        display.setTextSize(4);
        display.setTextColor(WHITE);
        display.setCursor(10, 35);
        display.println(String(hour(time_counting)) + ":" + String(minute(time_counting)));

        display.setTextSize(1);
        display.setTextColor(WHITE);
        display.setCursor(SCREEN_WIDTH/2 + 50, 50);
        display.println(second(time_counting));
        display.display();

        vTaskDelay(1000 / portTICK_PERIOD_MS );  // one tick delay (15ms) in between reads for stability
      }
    }
    vTaskDelay(2000 / portTICK_PERIOD_MS );  // one tick delay (15ms) in between reads for stability
  }
}


void TaskClientManagement(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
  AnalogReadSerial
  folow the time the counting time. and activate diferents events.
*/
  char comand_recieved;
  WiFiClient client;
        //mesages to server
        uint8_t buffer[150];
        Device message = Device_init_zero;
  for (;;)
  {
    if(WiFi.status() == WL_CONNECTED && WiFi.status() != WL_DISCONNECTED){
      if (!client.connected()){
        if (!client.connect(host, port)) {
          USB_Serial_Printl(String("connection server failed"));
          vTaskDelay(1500);
        }
      }
      else{

        pb_ostream_t stream = pb_ostream_from_buffer(buffer, sizeof(buffer));
        message.device_ID = Device_ID;
        message.hour = hour(time_counting);
        message.minute = minute(time_counting);
        message.second = second(time_counting);
        bool status = pb_encode(&stream, Device_fields, &message);
        if (stream.bytes_written<65535){
          client.printf("%04x", stream.bytes_written);
          for(int i = 0; i<stream.bytes_written; i++){
            client.printf("%02x", buffer[i]);
          }
        }
        // wait for confirmation data to be available
        unsigned long timeout = millis();
        while (client.available() == 0) {
          if (millis() - timeout > 5000) {
            USB_Serial_Printl(String(">>> Client Timeout !"));
            client.stop();
            vTaskDelay(1500);
            break;
          }
        }
        if (client.connected()){
          while (client.available()) {
            comand_recieved = static_cast<char>(client.read());
          }
          if (comand_recieved=='k'){
            client.stop();
            comand_recieved = 'o';
          }
        }
      }
    }
  vTaskDelay(2500);  // one tick delay (15ms) in between reads for stability
  }
} 


void TaskScanNetwork(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
  
  folow the time the counting time. and activate diferents events.
*/
  for (;;){
    if(WiFi.status() != WL_CONNECTED && WiFi.status() != WL_IDLE_STATUS && WiFi.status() == WL_DISCONNECTED){
      Dedicate_Network_Avaible = false;
      USB_Serial_Printl(String("Device disconected"));      
      int n = WiFi.scanNetworks();
      if (n == 0) {
        vTaskDelay(1000);
        USB_Serial_Printl(String("no network found"));
      } else {
        for (int i = 0; i < n; ++i) {
          // look for the network
          if(strcmp(ssid, WiFi.SSID(i).c_str())==0){
            USB_Serial_Printl(String("Dedicated network found signal: "  + char(WiFi.RSSI(i))));
            if(abs(WiFi.RSSI(i))<=75){
              Dedicate_Network_Avaible = true;
            }
            break;
          }
        }
        vTaskDelay(1000);
        // Delete the scan result to free memory for code below.
        WiFi.scanDelete();
      }
    }
    vTaskDelay(1000);
  }
}


void TaskConectedWifi(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
  AnalogReadSerial
  folow the time the counting time. and activate diferents events.
*/
  for (;;){
    if(Dedicate_Network_Avaible && WiFi.status() != WL_CONNECTED && WiFi.status() == WL_DISCONNECTED){
      // Attempt Connection
      USB_Serial_Printl(String("Trying to connect to Dedicated network"));
      WiFi.begin(ssid, password);
      while(WiFi.status() == WL_IDLE_STATUS && WiFi.status() != WL_CONNECT_FAILED && WiFi.status() != WL_CONNECTED){
        vTaskDelay(1000 / portTICK_PERIOD_MS );  // wait for a second
      }
          // config wifi network  
    if (!WiFi.config(local_IP, gateway, subnet, primaryDNS, secondaryDNS)){
      USB_Serial_Printl(String("Configuration Failed!"));
    }
    }
    if(WiFi.status() == WL_CONNECTED && WiFi.status() != WL_DISCONNECTED){
      USB_Serial_Printl(String("Device Wifi Conected"));
      vTaskDelay(60000);
    }
    vTaskDelay(1000);
  }
}


void USB_Serial_Printl(String text){
  if (Serial && USBSemaphore != NULL){
    if (xSemaphoreTake(USBSemaphore, ( TickType_t ) 10 ) == pdTRUE){
      Serial.println(text);
      vTaskDelay(400);
      xSemaphoreGive( USBSemaphore );
    }
  }
}


void TaskUSBSerialMacAdress(void *pvParameters)  // This is a task.
{
  (void) pvParameters;
  
/*
print the mac adress trought serial comunication
*/
  for (;;){
    if(Serial){
      USB_Serial_Printl(" ");
      if(WiFi.status() == WL_CONNECTED && WiFi.status() != WL_DISCONNECTED){
        USB_Serial_Printl("\t\t\t\t" + String("Mac adress: ") +
                          String(WiFi.macAddress().c_str()));
        USB_Serial_Printl("\t\t\t\t" + String("IP Device adress: ") + 
                          String(WiFi.localIP().toString().c_str()));
      }
      USB_Serial_Printl(" ");
    }
    vTaskDelay(30000);
  }
}
