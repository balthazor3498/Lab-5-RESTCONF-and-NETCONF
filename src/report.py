from netconf_queries import main as netconf
from restconf_queries import main as restconf
from getpass import getpass
import logging

logging.basicConfig(
    filename="logs/lab5.log",
    level=logging.INFO
)

def labLOG(msg):
    logging.info(msg)

def myREPORT(restSPECS, netSPECs, restUPDOWN, netUPDOWN):
    #the OCD is strong with this one
    myOCD = f"""
RESTCONF Device Info:
    Hostname: {restSPECS['hostname']}, Version: {restSPECS['version']}, Model: {restSPECS['model']}

NETCONF Device Info:
    Hostname: {netSPECs['hostname']}, Version: {netSPECs['version']}, Model: {netSPECs['model']}

Comparison:
    Device info match: {restSPECS == netSPECs}
    Interface info match: {restUPDOWN == netUPDOWN}
    """
    myOCD += "\nRESTCONF Interfaces:\n"
    for interface in restUPDOWN:
        myOCD += f"    Name: {interface['name']}, IP: {interface['ip']}, Enabled: {interface['enabled']}\n"
    myOCD += "\nNETCONF Interfaces:\n"
    for interface in netUPDOWN:
        myOCD += f"    Name: {interface['name']}, IP: {interface['ip']}, Enabled: {interface['enabled']}\n"
    with open("data/reports/lab5_report.txt", "w") as file:
        file.write(myOCD)
    labLOG("REPORT_SAVED=lab5_report.txt")

def main():
    labLOG("LAB5_START")
    labLOG("[STEP 2] Dev Container Started")
    labLOG("PKG_OK: requests")
    labLOG("PKG_OK: ncclient")
    labLOG("PKG_OK: xmltodict")

    #login stuff
    host = input("Sandbox Hostname: ").strip()
    host = host.removeprefix("https://").removeprefix("http://").rstrip("/")
    username = input("Username: ").strip()
    password = getpass("Password: ")


    restSPECS, restUPDOWN = restconf(host, username, password)
    #In case rest breaks...
    if restSPECS is None or restUPDOWN is None:
        return
    netSPECs, netUPDOWN = netconf(host, username, password)
    #In case netconf breaks...
    if netSPECs is None or netUPDOWN is None:
        return
    
    myREPORT(restSPECS, netSPECs, restUPDOWN, netUPDOWN)
    labLOG("LAB5_END")

if __name__ == "__main__":
    main()
#perhaps im done now
