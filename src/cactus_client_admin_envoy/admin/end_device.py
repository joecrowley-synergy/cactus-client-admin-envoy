import datetime as dt
import logging

from envoy.admin.manager.site import SiteManager
from envoy.server.model import Site, Aggregator, AggregatorCertificateAssignment, NULL_AGGREGATOR_ID, Certificate
from cactus_client.model.context import ExecutionContext
from cactus_client.model.execution import ActionResult, StepExecution
from cactus_test_definitions.server.test_procedures import ClientType
import sqlalchemy as sa

from cactus_client_admin_envoy.admin import database

STANDARD_LFDI_PREFIX = "ABCDE1234567890ABCDE1234567890AB"

logger = logging.getLogger(__name__)

async def create_end_device(step: StepExecution, context: ExecutionContext) -> None:
    # Create an AsyncSession
    logger.info("Attempting to create device")
    async with database.begin_session() as session:
        # Get the client
        client_context = context.clients_by_alias[step.client_alias]
        client_config = client_context.client_config

        lfdi = client_config.lfdi
        sfdi = client_config.sfdi
        registration_pin = client_config.pin

        site_lfdi = lfdi

        now = dt.datetime.now(tz=dt.timezone.utc)

        agg_id = NULL_AGGREGATOR_ID
        if client_config.type is ClientType.AGGREGATOR:
            cert = Certificate(
                    lfdi=lfdi,
                    expiry=dt.datetime.max,
                )
            session.add(cert)
            agg = Aggregator(
                name="CACTUS_ADMIN_AGGREGATOR",
            )
            session.add(agg)
            agg_cert = AggregatorCertificateAssignment(
                certificate_id=cert.certificate_id,
                aggregator_id=agg.aggregator_id,
            )
            session.add(agg_cert)
            agg_id = agg.aggregator_id

            site_lfdi = f"{STANDARD_LFDI_PREFIX}{client_config.pen:08d}"

        session.add(
            Site(
                aggregator_id=agg_id,
                timezone_id="Australia/Brisbane",
                created_time=now,
                changed_time=now,
                lfdi=site_lfdi.upper(),
                sfdi=sfdi,
                device_category=0,
                registration_pin=registration_pin,
            )
        )
        await session.commit()


async def delete_end_device(step: StepExecution, context: ExecutionContext) -> None:
    async with database.begin_session() as session:
        client_context = context.clients_by_alias[step.client_alias]
        client_config = client_context.client_config

        lfdi = client_config.lfdi
        
        if client_config.type is ClientType.DEVICE:
            stmt = sa.select(Site).where(Site.lfdi == lfdi)
            devices = await session.scalars(stmt)
            device = devices.one()
            await session.delete(device)

        await session.commit()





