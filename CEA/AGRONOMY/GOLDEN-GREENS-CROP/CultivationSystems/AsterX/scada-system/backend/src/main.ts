/**
 * NestJS Application Entry Point
 */

import { NestFactory } from '@nestjs/core';
import { SwaggerModule, DocumentBuilder } from '@nestjs/swagger';
import { AppModule } from './app.module';

async function bootstrap() {
  const app = await NestFactory.create(AppModule);

  // Enable CORS
  app.enableCors({
    origin: '*',
    credentials: true,
  });

  // Swagger documentation
  const config = new DocumentBuilder()
    .setTitle('SCADA System API')
    .setDescription('Multi-speed Cosmodynamic SCADA Architecture')
    .setVersion('1.0')
    .addTag('system')
    .addTag('devices')
    .addTag('scenarios')
    .addTag('alerts')
    .build();

  const document = SwaggerModule.createDocument(app, config);
  SwaggerModule.setup('api/docs', app, document);

  const PORT = process.env.PORT || 3000;
  await app.listen(PORT);

  console.log(`
╔════════════════════════════════════════════════════════════════╗
║   🜀 SCADA API Server Running                                 🜀   ║
║   Port: ${PORT}                                              ║
║   Docs: http://localhost:${PORT}/api/docs              ║
╚════════════════════════════════════════════════════════════════╝
  `);
}

bootstrap();
