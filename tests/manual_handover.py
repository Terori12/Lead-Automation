from src.crm.database import get_handover_requests

print("Checking human handover queue...")

requests = get_handover_requests()

print("Total handover requests:", len(requests))

if requests:
    for request in requests:
        print("\nHandover record:")
        print(request)
else:
    print("No handover requests found.")