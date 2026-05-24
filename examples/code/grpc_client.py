import grpc
import person_pb2_grpc
import person_pb2


    
with grpc.insecure_channel("localhost:50051") as channel:
    stub = person_pb2_grpc.GetMessageStub(channel=channel)
    response = stub.GetMessage(
        person_pb2.RequestMessage(message="unchi")
    )
    print(f"client:{response}")