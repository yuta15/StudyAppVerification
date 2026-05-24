from concurrent import futures
import grpc
import person_pb2_grpc
import grpc_servicer 


def server():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    person_pb2_grpc.add_GetMessageServicer_to_server(grpc_servicer.GetMessageServicer(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    server()