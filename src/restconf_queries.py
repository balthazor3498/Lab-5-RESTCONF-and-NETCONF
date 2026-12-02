import requests
import json
import logging
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logging.basicConfig(
    filename="logs/lab5.log",
    level=logging.INFO
)

def labLOG(msg):
    logging.info(msg)

def askIT(url, headers, username, password):
    response = requests.get(url, headers=headers, auth=(username, password), verify=False, timeout=10)
    response.raise_for_status()
    return response.json()

def specs(url, headers, username, password):
    url = f"{url}Cisco-IOS-XE-native:native"
    try:
        data = askIT(url, headers, username, password)
        with open("data/restconf_specs.json", "w") as file:
            json.dump(data, file, indent=4)

        byPASS = data["Cisco-IOS-XE-native:native"]
        hostname = byPASS["hostname"]
        version = byPASS["version"]
        model = byPASS["license"]["udi"]["pid"]

        labLOG("RESTCONF_REQ_OK:specs")
        labLOG("RAW_SAVED=restconf_specs.json")
        labLOG("PARSE_JSON_OK:specs")

        return {"hostname": hostname, "version": version, "model": model}
    
    except (requests.RequestException, ValueError, KeyError) as e:
        labLOG(f"RESTCONF_REQ_FAIL:specs - {e}")
        return None

def interfaces(url, headers, username, password):
    url = f"{url}ietf-interfaces:interfaces"
    try:
        data = askIT(url, headers, username, password)
        with open("data/restconf_interfaces.json", "w") as file:
            json.dump(data, file, indent=4)

        interfaces = data["ietf-interfaces:interfaces"]["interface"]
        all_interfaces = []
        for interface in interfaces:
            name = interface["name"]
            enabled = interface["enabled"]
            if "ietf-ip:ipv4" in interface and "address" in interface["ietf-ip:ipv4"]:
                ip = interface["ietf-ip:ipv4"]["address"][0]["ip"]
            else:
                ip = None
            all_interfaces.append({"name": name, "ip": ip,"enabled": enabled})

        labLOG("RESTCONF_REQ_OK:interfaces")
        labLOG("RAW_SAVED=restconf_interfaces.json")
        labLOG("PARSE_JSON_OK:interfaces")

        return all_interfaces

    except (requests.RequestException, ValueError, KeyError, IndexError) as e:
        labLOG(f"RESTCONF_REQ_FAIL:interfaces - {e}")
        return None
    
def main(host, username, password):
    url = f"https://{host}/restconf/data/"
    headers = {"Accept": "application/yang-data+json"}
    labLOG(f"CONNECT_OK: RESTCONF")
    wiki = specs(url, headers, username, password)
    upDOWN = interfaces(url, headers, username, password)
    return wiki, upDOWN
