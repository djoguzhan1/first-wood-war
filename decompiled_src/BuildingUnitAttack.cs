using System;

[Serializable]
public class BuildingUnitAttack
{
	public float speed;

	public float sightRange;

	public float minRange;

	public float maxRange;

	public BuildingUnitAttack()
	{
		speed = 3f;
	}
}
