from uuid import UUID

from fastapi import status


def test_create_shipment_new_chain(
    client, sample_operator, sample_ports, sample_vessel
):
    load_port, dis_port = sample_ports
    payload = {
        "deal_number": 1001,
        "vessel_id": sample_vessel.id,
        "loadport_id": load_port.id,
        "disport_id": dis_port.id,
        "operator_id": sample_operator.id,
    }

    response = client.post("/shipments/", json=payload)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()

    # Check that UUIDs are generated
    assert "uuid" in data
    assert "chain_uuid" in data
    assert UUID(data["uuid"])
    assert UUID(data["chain_uuid"])

    # Check default status
    assert data["status"] == "DRAFT"


def test_create_shipment_existing_chain(
    client, sample_operator, sample_ports, sample_vessel
):
    load_port, dis_port = sample_ports

    # First, create a shipment to generate a chain
    payload1 = {
        "deal_number": 1002,
        "vessel_id": sample_vessel.id,
        "loadport_id": load_port.id,
        "disport_id": dis_port.id,
        "operator_id": sample_operator.id,
    }
    response1 = client.post("/shipments/", json=payload1)
    assert response1.status_code == status.HTTP_200_OK
    chain_uuid = response1.json()["chain_uuid"]

    # Add another shipment to the same chain
    payload2 = {
        "deal_number": 1003,
        "vessel_id": sample_vessel.id,
        "loadport_id": load_port.id,
        "disport_id": dis_port.id,
        "operator_id": sample_operator.id,
        "chain_uuid": chain_uuid,
    }
    response2 = client.post("/shipments/", json=payload2)
    data2 = response2.json()

    # Check chain UUID matches
    assert data2["chain_uuid"] == chain_uuid
    assert UUID(data2["uuid"])  # New shipment UUID generated


def test_get_shipment(client, sample_operator, sample_ports, sample_vessel):
    load_port, dis_port = sample_ports
    payload = {
        "deal_number": 2001,
        "vessel_id": sample_vessel.id,
        "loadport_id": load_port.id,
        "disport_id": dis_port.id,
        "operator_id": sample_operator.id,
    }

    response = client.post("/shipments/", json=payload)
    shipment_uuid = response.json()["uuid"]

    # Retrieve shipment
    get_resp = client.get(f"/shipments/{shipment_uuid}")
    assert get_resp.status_code == status.HTTP_200_OK
    data = get_resp.json()
    assert data["uuid"] == shipment_uuid
    assert data["deal_number"] == 2001


def test_list_shipments(client, sample_operator, sample_ports, sample_vessel):
    load_port, dis_port = sample_ports

    # Create multiple shipments
    uuids = []
    for i in range(3):
        payload = {
            "deal_number": 3000 + i,
            "vessel_id": sample_vessel.id,
            "loadport_id": load_port.id,
            "disport_id": dis_port.id,
            "operator_id": sample_operator.id,
        }
        response = client.post("/shipments/", json=payload)
        uuids.append(response.json()["uuid"])

    # List shipments
    list_resp = client.get("/shipments/")
    assert list_resp.status_code == status.HTTP_200_OK
    data = list_resp.json()
    # Ensure all shipments are listed
    returned_uuids = [s["uuid"] for s in data]
    for u in uuids:
        assert u in returned_uuids


def test_create_shipment_invalid_chain(
    client, sample_operator, sample_ports, sample_vessel
):
    load_port, dis_port = sample_ports
    payload = {
        "deal_number": 4001,
        "vessel_id": sample_vessel.id,
        "loadport_id": load_port.id,
        "disport_id": dis_port.id,
        "operator_id": sample_operator.id,
        "chain_uuid": "00000000-0000-0000-0000-000000000000",  # Non-existent
    }
    response = client.post("/shipments/", json=payload)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Chain not found" in response.text
