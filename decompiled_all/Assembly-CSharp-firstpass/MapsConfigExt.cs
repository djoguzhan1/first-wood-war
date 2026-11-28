public abstract class MapsConfigExt : MonoBehaviourExt
{
	private static MapsConfigExt instanceExt;

	public void Awake()
	{
		instanceExt = this;
	}

	public static void getAndPublishMap(int level)
	{
		instanceExt._getAndPublishMap(level);
	}

	protected abstract void _getAndPublishMap(int level);
}
