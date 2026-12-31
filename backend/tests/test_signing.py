


from pytest import MonkeyPatch
from Handlers import DBHandler
from API.messages import Messages



PROJECT = "test_project"
FILE_NAME = "report.txt"




def test_project_leader_can_sign_file(leader_client, monkeypatch: MonkeyPatch):

    captured = {}

    monkeypatch.setattr(
        DBHandler,
        "user_can_access_project",
        lambda user_id, project: True
    )

    monkeypatch.setattr(
        DBHandler,
        "get_project_id",
        lambda project: "b38aeee5-2a23-4bf8-b707-c3e07d5a6561"
    )

    def fake_sign(
        user_id,
        project_id,
        file_name,
        get_key
    ):
        captured["user_id"] = user_id
        captured["project_id"] = project_id
        captured["file_name"] = file_name
        captured["key_function"] = get_key

        return {
            "signature": "example signature",
            "signer_id": "1fc4eb39-4e5d-4d9e-aaaf-02184eccf373"
        }

    monkeypatch.setattr(
        DBHandler,
        "sign_project_file",
        fake_sign
    )

    response = leader_client.post(
        f"/api/project/{PROJECT}/sign",
        json = {
            "file_name": FILE_NAME
        }
    )


    assert response.status_code == 200

    data = response.get_json()

    assert data["signature"] == "example signature"
    assert data["signer"] == "leader"

    assert captured["user_id"] == "1fc4eb39-4e5d-4d9e-aaaf-02184eccf373"
    assert captured["project_id"] == "b38aeee5-2a23-4bf8-b707-c3e07d5a6561"
    assert captured["file_name"] == FILE_NAME







def test_researcher_cannot_sign_file(researcher_client, monkeypatch: MonkeyPatch):

    signing_called = False

    def fake_sign(*args, **kwargs):
        nonlocal signing_called
        signing_called = True

        return {
            "signature": "forged_signature"
        }

    monkeypatch.setattr(
        DBHandler,
        "sign_project_file",
        fake_sign
    )

    response = researcher_client.post(
        f"/api/project/{PROJECT}/sign",
        json={
            "file_name": FILE_NAME
        }
    )

    assert response.status_code == 401

    assert "signature" not in response.get_json()
    assert signing_called == False







def test_project_leader_cannot_sign_other_project_file(leader_client, monkeypatch: MonkeyPatch):

    signing_called = False

    def fake_sign(*args, **kwargs):
        nonlocal signing_called
        signing_called = True

        return {
            "signature": "forged_signature"
        }

    monkeypatch.setattr(
        DBHandler,
        "user_can_access_project",
        lambda user_id, project: False
    )

    monkeypatch.setattr(
        DBHandler,
        "sign_project_file",
        fake_sign
    )

    response = leader_client.post(
        f"/api/project/{PROJECT}/sign",
        json={
            "file_name": FILE_NAME
        }
    )

    assert response.status_code == 401

    assert "signature" not in response.get_json()
    assert signing_called == False