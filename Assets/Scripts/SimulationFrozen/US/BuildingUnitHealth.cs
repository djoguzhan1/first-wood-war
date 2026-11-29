using System;

[Serializable]
public class BuildingUnitHealth
{
	public int regenerateCount;

	public float regenerateTime;

	public float lifes;

	public float shield;

	public virtual void hit(float damage)
	{
		if (!(shield <= 0f))
		{
			damage -= Math.pc(damage, shield);
		}
		lifes -= damage;
	}
}
