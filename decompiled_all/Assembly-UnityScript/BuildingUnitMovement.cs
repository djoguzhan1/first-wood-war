using System;

[Serializable]
public class BuildingUnitMovement
{
	public float angularSpeed;

	public float acceleration;

	public float speedFrom;

	public float speedTo;

	public BuildingUnitMovement()
	{
		angularSpeed = 360f;
		acceleration = 15f;
	}
}
