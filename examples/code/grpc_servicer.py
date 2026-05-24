import person_pb2 as person_pb2
import person_pb2_grpc as person_pb2_grpc


class GetMessageServicer(person_pb2_grpc.GetMessageServicer):
    def GetMessage(self, request, context):
        print(f"server {request.message}")
        return person_pb2.ResponseMessage(message="unko")