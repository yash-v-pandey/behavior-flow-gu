#L10 Socket programming hands-on (UDP)
from socket import * #importing socket module; helps to create
#sockets within program
serverName = "127.0.0.1" #or local host
"127.0.0.1"#"192.168.1.2"#'hostname'#server's IP address
#(precisely IPv4)
serverPort = 12020 #make sure NOT to use the reserved ports
#create a scoket at client side with name "client socket"
clientSocket = socket(AF_INET, SOCK_DGRAM) # 1st param. indicates
#internet, 2nd indicates its a UDP socket/and !TCP
message = input('Input lowercase sentence:')#built in function in
#python to read
#encode method converts message from string to byte type; and
#sendto method attaches complete address
#i.e., destination's (server) IP address and port number
clientSocket.sendto(message.encode(),(serverName, serverPort))
#when a packet ARRIVES FROM the Internet at the clients data is
#put into the variable modified Message
#packett actually need this server address information, since it
#already knows the server address
#from the outset. The method recvfrom takes the buffer size 1024
#as input.
modifiedMessage, serverAddress = clientSocket.recvfrom(1024)
#back from byte to string, but the string will be now in
#UPPERCASE as done by the Server
print(modifiedMessage.decode())
clientSocket.close()