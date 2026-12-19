import { Module } from '@nestjs/common';
import { InputSyncGateway } from './input-sync/input-sync.gateway';

@Module({
  providers: [InputSyncGateway],
})
export class AppModule {}
