public class MonoBehaviourExtHalf : MonoBehaviourExt
{
	private int __updateCounter;

	public virtual void Update()
	{
		__updateCounter++;
		if (__updateCounter == 1)
		{
			UpdateHalf();
			__updateCounter = 0;
		}
	}

	public virtual void UpdateHalf()
	{
	}
}
