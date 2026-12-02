from ncclient import manager
import xmltodict
import logging
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
logging.getLogger("ncclient").setLevel(logging.WARNING)
logging.basicConfig(
    filename="logs/lab5.log",
    level=logging.INFO
)

def labLOG(msg):
    logging.info(msg)

def connection(host, username, password):
    connection = manager.connect(
        host=host,
        port=830,
        username=username,
        password=password,
        hostkey_verify=False,
        device_params={'name': 'default'},
        allow_agent=False,
        look_for_keys=False,
        timeout=10
    )
    return connection

def specs(connection):
    try:
        response = connection.get_config(source='running')
        labLOG("NETCONF_RPC_OK:specs")
        with open("data/netconf_specs.xml", "w") as file:
            file.write(response.xml)
        data = xmltodict.parse(response.xml)
        labLOG("RAW_SAVED=netconf_specs.xml")
        labLOG("PARSE_XML_OK:specs")
        native = data['rpc-reply']['data']['native']
        hostname = native['hostname']
        version = native['version']
        model = native['license']['udi']['pid']
        return {"hostname": hostname, "version": version, "model": model}
    except Exception as e:
        labLOG(f"NETCONF_RPC_FAIL:specs - {e}")
        raise

def interfaces(connection):
    try:
        response = connection.get(filter=('subtree', '<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>'))
        labLOG("NETCONF_RPC_OK:interfaces")
        with open("data/netconf_interfaces.xml", "w") as file:
            file.write(response.xml)
        data = xmltodict.parse(response.xml)
        labLOG("RAW_SAVED=netconf_interfaces.xml")
        labLOG("PARSE_XML_OK:interfaces")
        ifDATA = data['rpc-reply']['data']['interfaces']['interface']
        all_interfaces = []
        for interface in ifDATA:
            name = interface['name']
            enabled = interface.get('enabled', 'false') == 'true'
            ip = None
            if 'ipv4' in interface and 'address' in interface['ipv4']:
                ip = interface['ipv4']['address']['ip']
            all_interfaces.append({"name": name, "ip": ip, "enabled": enabled})
        return all_interfaces
    except Exception as e:
        labLOG(f"NETCONF_RPC_FAIL:interfaces - {e}")
        raise

def main(host, username, password):
    lync = None
    try:
        lync = connection(host, username, password)
        labLOG("CONNECT_OK: NETCONF")
        device = specs(lync)
        upDOWN = interfaces(lync)
        return device, upDOWN
    except Exception as e:
        labLOG(f"NETCONF_CONNECTION_FAIL: {e}")
        raise

    finally:
        if lync is not None:
            lync.close_session()

