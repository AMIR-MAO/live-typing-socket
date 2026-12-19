import {
  SubscribeMessage,
  WebSocketGateway,
  WebSocketServer,
  OnGatewayConnection,
  OnGatewayDisconnect,
  MessageBody,
  ConnectedSocket,
} from '@nestjs/websockets';
import { Server, Socket } from 'socket.io';

/**
 * Relays single-character typing operations from controller clients to
 * consenting client machines. Roles are declared via the `role` query
 * parameter on connect and mapped to Socket.IO rooms.
 */
@WebSocketGateway({ cors: true })
export class InputSyncGateway
  implements OnGatewayConnection, OnGatewayDisconnect
{
  @WebSocketServer()
  server: Server;

  handleConnection(client: Socket) {
    const role = client.handshake.query.role;
    if (role === 'client') {
      client.join('clients');
    } else if (role === 'controller') {
      client.join('controllers');
    }
    console.log(`Client connected: ${client.id}, role: ${role}`);
  }

  handleDisconnect(client: Socket) {
    console.log(`Client disconnected: ${client.id}`);
  }

  @SubscribeMessage('sendArray')
  handleSendArray(
    @ConnectedSocket() client: Socket,
    @MessageBody() operations: unknown,
  ) {
    if (!client.rooms.has('controllers')) return;
    if (!Array.isArray(operations)) return;
    const valid = operations.filter(
      (op): op is string => typeof op === 'string' && op.length === 1,
    );
    this.server.to('clients').emit('operations', valid);
  }
}
