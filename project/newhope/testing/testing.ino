#include "Hardware.h"  // This includes all the hardware layer functions
#include <mcp_can.h>
#include <SPI.h>

long unsigned int rxId;
unsigned char len = 0;
unsigned char rxBuf[8];
char msgString[128];   

#define MCP_CS PA4
#define MCP_INT PB0

MCP_CAN CAN0(MCP_CS);

#define PROCESSOR_CHOICE ARDUINO

byte data[8] = {0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07};

void setup() {
  Serial.begin(115200);
  pinMode(MCP_INT, INPUT_PULLUP);

  if (CAN0.begin(MCP_ANY, CAN_500KBPS, MCP_8MHZ) == CAN_OK) {
    Serial.println("mcp2515_init_ok");
  } else {
    Serial.println("mcp2515_init_fail");
    while (1) { delay(10); }
  }
  CAN0.setMode(MCP_NORMAL);
  Serial.println("MCP INIT COMPLETE!");

  byte sndStat = CAN_Send_Message(0x00,data);
  Serial.println(sndStat);

  // // Optionally, load configuration from persistent storage
  // uint8_t configData[40];
  // if (Load_Struct(configData, sizeof(configData), "config.bin")) {
  //   Serial.println("Configuration loaded");
  // } else {
  //   Serial.println("Failed to load configuration");
  // }
}

void loop()
{

  if(!digitalRead(MCP_INT)){                          // If CAN0_INT pin is low, read receive buffer
    CAN0.readMsgBuf(&rxId, &len, rxBuf);
    Serial.print(rxId);
    Serial.print("  ");
    Serial.print(len);

    CAN_Read_Message(&rxId, rxBuf);
  }                         
  
    
}
  // uint32_t msgID;
  // uint8_t msgData[8];

  // // Check if a new CAN message has been received
  // if (CAN_Read_Message(&msgID, msgData)) {
  //   Serial.print("Received CAN message, ID: 0x");
  //   Serial.println(msgID, HEX);
  //   // Process message data as needed...
  // }

  // // Insert a delay to avoid flooding the CAN bus
  // CAN_Delay(100);

