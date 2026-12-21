/**
 * SCADA Module
 */

import { Module } from '@nestjs/common';
import { ScadaService } from './scada.service';
import { ScadaController } from './scada.controller';
import { ScadaGateway } from './scada.gateway';

@Module({
  controllers: [ScadaController],
  providers: [ScadaService, ScadaGateway],
  exports: [ScadaService],
})
export class ScadaModule {}
