"""Nhật ký (NotebookItemLog) của mục sổ tay."""


def _item(client, type_="maintenance", title="Máy lọc nước"):
    return client.post("/notebook-items", json={"type": type_, "title": title}).json()


def test_add_list_sorted_newest_first(client):
    it = _item(client)
    for d, c in [("2026-05-10", "Thay lõi 1-3"), ("2026-11-15", "Thay lõi 1-3 lần 2"),
                 ("2026-08-02", "Vệ sinh màng RO"), ("2026-11-15", "Kiểm tra TDS")]:
        r = client.post(f"/notebook-items/{it['id']}/logs", json={"log_date": d, "content": c})
        assert r.status_code == 201
    logs = client.get(f"/notebook-items/{it['id']}/logs").json()
    assert [(l["log_date"], l["content"]) for l in logs] == [
        ("2026-11-15", "Kiểm tra TDS"),          # cùng ngày: nhập sau đứng trên
        ("2026-11-15", "Thay lõi 1-3 lần 2"),
        ("2026-08-02", "Vệ sinh màng RO"),
        ("2026-05-10", "Thay lõi 1-3"),
    ]


def test_update_and_soft_delete(client):
    it = _item(client)
    log = client.post(f"/notebook-items/{it['id']}/logs",
                      json={"log_date": "2026-11-01", "content": "Bảo dưỡng"}).json()
    r = client.put(f"/notebook-logs/{log['id']}", json={"log_date": "2026-11-02", "content": " Bảo dưỡng định kỳ "})
    assert r.json()["log_date"] == "2026-11-02" and r.json()["content"] == "Bảo dưỡng định kỳ"
    r = client.put(f"/notebook-logs/{log['id']}", json={"content": "Chỉ đổi nội dung"})
    assert r.json()["log_date"] == "2026-11-02"
    assert client.delete(f"/notebook-logs/{log['id']}").status_code == 200
    assert client.get(f"/notebook-items/{it['id']}/logs").json() == []
    assert client.put(f"/notebook-logs/{log['id']}", json={"content": "x"}).status_code == 404


def test_validation_and_missing_item(client):
    it = _item(client)
    assert client.post(f"/notebook-items/{it['id']}/logs",
                       json={"log_date": "2026-11-01", "content": "   "}).status_code == 400
    assert client.post("/notebook-items/999999/logs",
                       json={"log_date": "2026-11-01", "content": "x"}).status_code == 404


def test_list_items_carries_summary_and_search_matches_log(client):
    it = _item(client, "service", "Internet FPT")
    other = _item(client, "child_milestone", "Bông")
    client.post(f"/notebook-items/{it['id']}/logs", json={"log_date": "2026-01-05", "content": "Gia hạn 6 tháng"})
    client.post(f"/notebook-items/{it['id']}/logs", json={"log_date": "2026-07-05", "content": "Gia hạn 12 tháng"})
    items = {i["id"]: i for i in client.get("/notebook-items").json()}
    assert items[it["id"]]["log_count"] == 2
    assert items[it["id"]]["last_log_date"] == "2026-07-05"
    assert items[it["id"]]["last_log_content"] == "Gia hạn 12 tháng"
    assert items[other["id"]]["log_count"] == 0
    found = client.get("/notebook-items", params={"q": "12 tháng"}).json()
    assert [i["id"] for i in found] == [it["id"]]
