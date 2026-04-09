# nsigii-iot

**NSIGII IoT Layer**: sensing, actuation, edge nodes, and policy bridge.

Part of the **OBINexus NSIGII Python SDK Suite**.

## Overview

The IoT layer connects physical sensors and actuators to the NSIGII governance framework through a five-layer architecture:

```
Sensing → Gateway → Edge → Cloud → Application
```

Every actuation command must pass through the `PolicyBridge`, which wraps it in an `Intent` and runs it through the full Trident pipeline. No actuation occurs without CONSENSUS.

## Key Components

- **`SensorReading`** — dataclass: `sensor_id`, `value`, `unit`, `timestamp`, `location`
- **`ActuationCommand`** — dataclass: `device_id`, `command`, `parameters`, `priority`
- **`PolicyBridge`** — gates actuations through `TridentPipeline`; returns `ActuationResult` or `None` (blocked)
- **`EdgeNode`** — local processing unit that aggregates readings and routes through the gateway
- **`IoTGateway`** — protocol bridge between sensor networks and the NSIGII cloud layer

## Usage

```python
from nsigii_iot.bridge import PolicyBridge
from nsigii_iot.sensor import SensorReading
from nsigii_iot.actuator import ActuationCommand

bridge = PolicyBridge()
reading = SensorReading(sensor_id="drone-01", value=-1.2, unit="dr", timestamp=1712694000.0)
cmd = ActuationCommand(device_id="motor-01", command="adjust_heading", parameters={"angle": 15})

result = bridge.handle(reading, cmd)
if result:
    print(f"Actuated: {result.executed}")
else:
    print("Blocked by NSIGII policy")
```

## Drift Theorem Integration

The IoT layer natively understands the Drift Theorem color states:

| Color | Dr | Dω | Meaning |
|-------|----|----|---------|
| BLUE | ~0 | ~0 | Still |
| GREEN | < −0.5 | < 0.15 | Approaching cleanly |
| ORANGE | < −0.5 | ≥ 0.15 | Approaching with rotation |
| RED | > 0.5 | any | Retreating |

## License

OBINexus Sovereign License 1.0 — © Nnamdi Michael Okpala / OBINexus
